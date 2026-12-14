"""Read a limited amount of text and preserve stable references into the source."""

if __name__ == "__main__":
    from run_local import main

    raise SystemExit(main())

from io import BytesIO
from pathlib import PurePath
import re
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from pypdf import PdfReader
from pypdf.errors import PyPdfError


FILE_LIMIT = 5 * 1024 * 1024
TEXT_LIMIT = 60_000
PDF_PAGE_LIMIT = 40
DOCX_XML_LIMIT = 3 * 1024 * 1024
MIN_WORDS = 20
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WORD = re.compile(r"[^\W_]+", re.UNICODE)


class MaterialError(ValueError):
    def __init__(self, message, **values):
        self.message = message
        self.values = values
        super().__init__(message.format(**values))


def normalize(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00ad", "")
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def text_blocks(text):
    """Expose paragraphs and keep very long paragraphs manageable."""
    blocks = []
    for paragraph in re.split(r"\n+", normalize(text)):
        words = paragraph.split()
        for index in range(0, len(words), 120):
            blocks.append(" ".join(words[index:index + 120]))
    return [{"label": f"Фрагмент {index}", "text": block} for index, block in enumerate(blocks, start=1)]


def pdf_blocks(raw):
    if b"%PDF-" not in raw[:1024]:
        raise MaterialError("Не удалось прочитать PDF. Проверьте файл или вставьте текст вручную.")
    try:
        pdf = PdfReader(BytesIO(raw))
        if pdf.is_encrypted:
            raise MaterialError("Этот PDF защищён паролем. Загрузите открытую копию.")
        if len(pdf.pages) > PDF_PAGE_LIMIT:
            raise MaterialError("В PDF больше {limit} страниц. Разделите его на части.", limit=PDF_PAGE_LIMIT)
        return [
            {"label": f"Страница {index}", "text": normalize(page.extract_text() or "")}
            for index, page in enumerate(pdf.pages, start=1)
        ]
    except MaterialError:
        raise
    except (PyPdfError, OSError, RecursionError, TypeError, ValueError, OverflowError, IndexError, KeyError) as exc:
        raise MaterialError("Не удалось прочитать PDF. Проверьте файл или вставьте текст вручную.") from exc


def docx_blocks(raw):
    try:
        with ZipFile(BytesIO(raw)) as document:
            entry = document.getinfo("word/document.xml")
            if entry.file_size > DOCX_XML_LIMIT:
                raise MaterialError("В документе слишком много текста. Сохраните его часть отдельным файлом.")
            root = ElementTree.fromstring(document.read(entry))
        paragraphs = [
            "".join(node.text or "" for node in part.iter(f"{WORD_NS}t"))
            for part in root.iter(f"{WORD_NS}p")
        ]
        return text_blocks("\n".join(paragraphs))
    except (BadZipFile, ElementTree.ParseError, KeyError, RuntimeError, NotImplementedError) as exc:
        raise MaterialError("Не удалось прочитать DOCX. Пересохраните документ или вставьте текст вручную.") from exc


def txt_blocks(raw):
    encodings = ("utf-16",) if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else ("utf-8-sig", "cp1251")
    for encoding in encodings:
        try:
            decoded = raw.decode(encoding)
        except UnicodeError:
            continue
        if not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", decoded):
            return text_blocks(decoded)
    raise MaterialError("Не удалось прочитать TXT. Сохраните его в UTF-8 или вставьте текст вручную.")


def read_material(upload, pasted):
    if upload and upload.filename:
        filename = PurePath(upload.filename.replace("\\", "/")).name
        extension = PurePath(filename).suffix.lower()
        reader = {".pdf": pdf_blocks, ".docx": docx_blocks, ".txt": txt_blocks}.get(extension)
        if reader is None:
            raise MaterialError("Поддерживаются файлы PDF, DOCX и TXT.")
        raw = upload.stream.read(FILE_LIMIT + 1)
        if len(raw) > FILE_LIMIT:
            raise MaterialError("Файл больше 5 МБ. Загрузите файл меньшего размера.")
        if not raw:
            raise MaterialError("Этот файл пуст. Выберите файл с текстом.")
        blocks, kind = reader(raw), extension[1:].upper()
        title_hint = PurePath(filename).stem
    else:
        if not pasted.strip():
            raise MaterialError("Загрузите файл или вставьте конспект.")
        if len(pasted) > TEXT_LIMIT:
            raise MaterialError("Текст длиннее 60 000 символов. Разделите конспект на части.")
        blocks, kind, title_hint = text_blocks(pasted), "Текст", "Новый материал"

    blocks = [block for block in blocks if block["text"]]
    if sum(len(block["text"]) for block in blocks) > TEXT_LIMIT:
        raise MaterialError("В материале больше 60 000 символов. Загрузите одну его часть.")
    words = sum(len(WORD.findall(block["text"])) for block in blocks)
    if words < MIN_WORDS:
        if kind == "PDF" and words == 0:
            raise MaterialError("В PDF нет текстового слоя. Скопируйте текст или распознайте скан перед загрузкой.")
        raise MaterialError("Для подготовки нужно хотя бы {limit} слов.", limit=MIN_WORDS)
    return blocks, kind, title_hint, words
