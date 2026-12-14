if __name__ == "__main__":
    from run_local import main

    raise SystemExit(main())

from contextlib import closing
from datetime import datetime
from functools import cache
from hmac import compare_digest
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
from urllib.parse import urlsplit

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.exceptions import BadRequest, RequestEntityTooLarge

from demo import DEMO_TRANSLATIONS
from i18n import LANGUAGES, LOCALES, source_label, translate
from materials import FILE_LIMIT, MaterialError, WORD, read_material, text_blocks
from study_ai import AIUnavailable, StudyAI, read_key
from study_engine import answer_question, study_pack


MATERIAL_LIMIT = 20
QUESTION_LIMIT = 500
TABS = {"summary": "Конспект", "cards": "Карточки", "quiz": "Тест", "chat": "Чат", "source": "Источник"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS materials (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    title TEXT NOT NULL,
    kind TEXT NOT NULL,
    words INTEGER NOT NULL,
    sources TEXT NOT NULL,
    pack TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    answers TEXT
);
CREATE INDEX IF NOT EXISTS materials_owner_date ON materials (owner, created_at DESC);
"""


@cache
def demo_material(language="ru"):
    title, text = DEMO_TRANSLATIONS[language]
    blocks = text_blocks(text)
    return {"id": "demo", "title": title, "kind": "Текст", "words": len(WORD.findall(text)),
            "sources": blocks, "pack": study_pack(blocks)}


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.environ.get("STUDYBUDDY_DATABASE", str(Path(app.instance_path) / "studybuddy.sqlite3")),
        AI_KEY_FILE=str(Path(app.instance_path) / "ai.key"),
        SECRET_KEY=os.environ.get("STUDYBUDDY_SECRET_KEY"),
        SESSION_COOKIE_NAME="studybuddy_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("STUDYBUDDY_HTTPS") == "1",
        MAX_CONTENT_LENGTH=FILE_LIMIT + 64 * 1024,
        MAX_FORM_MEMORY_SIZE=512 * 1024,
        MAX_FORM_PARTS=12,
    )
    if config:
        app.config.update(config)

    if "AI_CLIENT" in app.config:
        ai = app.config["AI_CLIENT"]
    else:
        key = read_key(app.config["AI_KEY_FILE"])
        ai = StudyAI(key) if key else None

    database = Path(app.config["DATABASE"])
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=4)) as connection, connection:
        connection.executescript(SCHEMA)
        if not app.secret_key:
            connection.execute("INSERT OR IGNORE INTO settings VALUES ('session_secret', ?)", (secrets.token_hex(32),))
            app.secret_key = connection.execute("SELECT value FROM settings WHERE key = 'session_secret'").fetchone()[0]

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database, timeout=4)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_connection(_error):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    @app.before_request
    def confirm_session():
        if request.endpoint == "static":
            return
        if request.method == "POST":
            token = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
            expected = session.get("csrf_token")
            if expected is None or not compare_digest(token.encode("utf-8"), expected.encode("utf-8")):
                abort(400, "Обновите страницу и повторите действие.")
        session.setdefault("owner", secrets.token_urlsafe(24))
        session.setdefault("csrf_token", secrets.token_urlsafe(24))
        if not session.permanent:
            session.permanent = True

    @app.after_request
    def add_headers(response):
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; "
            "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        return response

    def language():
        selected = session.get("language", "ru")
        return selected if selected in LANGUAGES else "ru"

    def t(message, **values):
        return translate(language(), message, **values)

    @app.context_processor
    def preferences():
        selected = language()
        return dict(t=t, language=selected, languages=LANGUAGES, locale=LOCALES[selected],
                    source_label=lambda label: source_label(selected, label), cloud_processing=ai is not None)

    @app.template_filter("short_date")
    def short_date(value):
        return datetime.fromisoformat(value).strftime("%d.%m.%Y")

    def list_materials():
        return db().execute("SELECT id, title, kind, words, created_at FROM materials WHERE owner = ? "
                            "ORDER BY created_at DESC, rowid DESC", (session["owner"],)).fetchall()

    def get_material(material_id):
        if material_id == "demo":
            answers = session.get("demo_answers")
            answers = answers.get(language()) if isinstance(answers, dict) else answers if language() == "ru" else None
            return {**demo_material(language()), "answers": answers}
        row = db().execute("SELECT * FROM materials WHERE id = ? AND owner = ?",
                           (material_id, session["owner"])).fetchone()
        if row is None:
            abort(404)
        return {**dict(row), "sources": json.loads(row["sources"]), "pack": json.loads(row["pack"]),
                "answers": json.loads(row["answers"]) if row["answers"] is not None else None}

    @app.get("/")
    def home():
        return render_template("home.html", active="home", materials=list_materials()[:3], demo_title=DEMO_TRANSLATIONS[language()][0])

    @app.get("/library")
    def library():
        return render_template("library.html", active="library", materials=list_materials(), demo_title=DEMO_TRANSLATIONS[language()][0])

    @app.get("/business")
    def business():
        return render_template("business.html", active="business")

    @app.post("/preferences/language")
    def set_language():
        selected = request.form.get("language")
        if selected in LANGUAGES:
            session["language"] = selected
        try:
            current = urlsplit(request.form.get("next", ""))
        except ValueError:
            current = urlsplit("/")
        if current.netloc or current.scheme or not re.fullmatch(r"/(?:library|business|materials/(?:demo|[a-f0-9]{24}))?", current.path):
            return redirect(url_for("home"), code=303)
        return redirect(current.path + (f"?{current.query}" if current.query else ""), code=303)

    @app.get("/health")
    def health():
        db().execute("SELECT 1 FROM materials LIMIT 1").fetchone()
        return jsonify(status="ok")

    @app.post("/materials")
    def upload_material():
        pasted = request.form.get("text", "")
        title = request.form.get("title", "").strip()
        mode = request.form.get("mode", "file")
        try:
            blocks, kind, hint, words = read_material(request.files.get("file"), pasted)
            if not title:
                title = t(hint) if kind == "Текст" else hint
            if len(list_materials()) >= MATERIAL_LIMIT:
                raise MaterialError("В этом браузере уже есть {limit} материалов. Удалите один из библиотеки.", limit=MATERIAL_LIMIT)
            pack = None
            if ai is not None:
                try:
                    pack = ai.create_pack(blocks, language())
                except AIUnavailable as error:
                    app.logger.warning("Study material generation failed (%s)", error)
                    flash(t("Материал подготовлен в упрощённом режиме."))
            if pack is None:
                pack = study_pack(blocks)
            if not pack["summary"]:
                raise MaterialError("В тексте мало связных фрагментов. Добавьте несколько предложений.")
            material_id = secrets.token_hex(12)
            with db() as connection:
                inserted = connection.execute(
                    "INSERT INTO materials (id, owner, title, kind, words, sources, pack) "
                    "SELECT ?, ?, ?, ?, ?, ?, ? WHERE "
                    "(SELECT COUNT(*) FROM materials WHERE owner = ?) < ?",
                    (material_id, session["owner"], title[:100], kind, words,
                     json.dumps(blocks, ensure_ascii=False), json.dumps(pack, ensure_ascii=False),
                     session["owner"], MATERIAL_LIMIT),
                ).rowcount
            if not inserted:
                raise MaterialError("В этом браузере уже есть {limit} материалов. Удалите один из библиотеки.", limit=MATERIAL_LIMIT)
        except MaterialError as error:
            return render_template("home.html", active="home", materials=list_materials()[:3],
                                   demo_title=DEMO_TRANSLATIONS[language()][0], upload_error=t(error.message, **error.values),
                                   draft=pasted[:60_000], draft_title=title[:100], mode=mode), 422
        return redirect(url_for("material", material_id=material_id), code=303)

    @app.get("/materials/<material_id>")
    def material(material_id):
        item = get_material(material_id)
        tab = request.args.get("tab", "summary")
        if tab not in TABS:
            abort(404)
        quiz = item["pack"]["quiz"]
        answers = item["answers"]
        score = sum(answers[index] == question["correct"] for index, question in enumerate(quiz)) if answers else None
        review = sorted({question["source"] for index, question in enumerate(quiz)
                         if answers and answers[index] != question["correct"]})
        return render_template("material.html", active="library", item=item, tab=tab, tabs=TABS,
                               score=score, review=review)

    @app.post("/materials/<material_id>/quiz")
    def check_quiz(material_id):
        item = get_material(material_id)
        quiz = item["pack"]["quiz"]
        if not quiz:
            abort(404)
        try:
            answers = [int(request.form[f"answer_{index}"]) for index in range(len(quiz))]
        except (ValueError, BadRequest):
            abort(400, "Выберите ответ на каждый вопрос.")
        if any(answer not in range(len(question["choices"])) for answer, question in zip(answers, quiz)):
            abort(400, "Один из ответов недоступен. Откройте тест ещё раз.")
        if material_id == "demo":
            previous = session.get("demo_answers", {})
            session["demo_answers"] = {**(previous if isinstance(previous, dict) else {"ru": previous}), language(): answers}
        else:
            with db() as connection:
                connection.execute("UPDATE materials SET answers = ? WHERE id = ? AND owner = ?",
                                   (json.dumps(answers), material_id, session["owner"]))
        return redirect(url_for("material", material_id=material_id, tab="quiz"), code=303)

    @app.post("/materials/<material_id>/quiz/reset")
    def reset_quiz(material_id):
        get_material(material_id)
        if material_id == "demo":
            previous = session.get("demo_answers", {})
            if isinstance(previous, dict):
                session["demo_answers"] = {key: value for key, value in previous.items() if key != language()}
            else:
                session.pop("demo_answers", None)
        else:
            with db() as connection:
                connection.execute("UPDATE materials SET answers = NULL WHERE id = ? AND owner = ?",
                                   (material_id, session["owner"]))
        return redirect(url_for("material", material_id=material_id, tab="quiz"), code=303)

    @app.post("/materials/<material_id>/chat")
    def chat(material_id):
        item = get_material(material_id)
        payload = request.get_json(silent=True)
        question = payload.get("question", "") if isinstance(payload, dict) else ""
        if not isinstance(question, str) or not 2 <= len(question.strip()) <= QUESTION_LIMIT:
            return jsonify(error=t("Введите вопрос длиной от 2 до 500 символов.")), 422
        answer = ""
        if ai is None:
            matches = answer_question(item["sources"], question.strip())
            match_label = "Обычный поиск нашёл следующие фрагменты."
        else:
            try:
                answer, matches = ai.answer(item["sources"], question.strip(), language())
            except AIUnavailable as error:
                app.logger.warning("Study chat failed (%s)", error)
                return jsonify(error=t("Ответы временно недоступны. Попробуйте ещё раз чуть позже.")), 503
            match_label = "Цитаты из материала"
        sources = [{"text": match["text"], "label": source_label(language(), item["sources"][match["source"] - 1]["label"]),
                    "url": url_for("material", material_id=material_id, tab="source", _anchor=f"source-{match['source']}")}
                   for match in matches]
        message = match_label if sources else "В материале не нашлось ответа. Попробуйте назвать конкретную тему или термин."
        return jsonify(sources=sources, answer=answer, message=t(message))

    @app.post("/materials/<material_id>/delete")
    def delete_material(material_id):
        if material_id == "demo":
            abort(404)
        with db() as connection:
            deleted = connection.execute("DELETE FROM materials WHERE id = ? AND owner = ?",
                                         (material_id, session["owner"])).rowcount
        if not deleted:
            abort(404)
        flash(t("Материал удалён."))
        return redirect(url_for("library"), code=303)

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def request_error(error):
        if isinstance(error, RequestEntityTooLarge):
            message = "Запрос слишком большой. Максимальный размер файла — 5 МБ."
        elif error.code == 404:
            message = "Этот материал или страница недоступны."
        else:
            message = error.description
        if request.endpoint == "chat":
            return jsonify(error=t(message)), error.code
        return render_template("error.html", code=error.code, message=t(message)), error.code

    return app
