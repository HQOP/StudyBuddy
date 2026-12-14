if __name__ == "__main__":
    from run_local import main

    raise SystemExit(main())

DEMO_TITLE = "Основы продуктового дизайна"

DEMO_TEXT = """Продуктовый дизайн начинается с исследования потребностей людей. Команда выясняет, в каком контексте человек сталкивается с проблемой и как решает её сейчас.

Интервью строят вокруг реальных недавних ситуаций. Открытые вопросы помогают узнать конкретные действия человека и причины его выбора.

Пользовательский сценарий описывает последовательность действий от возникновения потребности до результата. В сценарии отмечают точки, где человек застревает или меняет решение.

Гипотеза связывает наблюдаемую проблему с ожидаемым результатом. Команда заранее определяет, по какому признаку поймёт, что изменение помогло.

Прототип позволяет проверить идею до полноценной разработки. Бумажный эскиз подходит для проверки структуры, а интерактивный макет позволяет пройти весь сценарий.

Юзабилити-тест наблюдает, как участник самостоятельно выполняет конкретную задачу. Модератор избегает подсказок и записывает моменты затруднения.

Доступность помогает пользоваться продуктом людям с разными возможностями. Например, контрастный текст легче читать, а навигация с клавиатуры позволяет обходиться без мыши.

Метрика завершения показывает долю людей, которые дошли до полезного результата. Сравнивать версии разумно при одинаковом определении успешного действия.

Приоритизация помогает выбрать следующий шаг при ограниченном времени. Команда оценивает ожидаемую пользу для пользователя и трудоёмкость реализации.

Итерация завершает цикл проверки и улучшения. После тестирования команда исправляет самое существенное препятствие и повторяет проверку на новом прототипе."""

DEMO_TRANSLATIONS = {
    "ru": (DEMO_TITLE, DEMO_TEXT),
    "en": ("Product design fundamentals", """Product design begins with research into people’s needs. A team learns when people encounter a problem and what they do about it today.

Interviews focus on real, recent situations. Open-ended questions help people describe what they did and why they made those choices.

A user journey describes the sequence of actions from an initial need to a result. Along the journey, a designer marks places where people hesitate or change direction.

A hypothesis connects an observed problem to an expected outcome. Before the test, the team decides what evidence would show that the change helped.

A prototype lets a team test an idea before building the full product. A paper sketch can test structure, while an interactive mock-up allows people to complete an entire journey.

A usability test observes a participant as they try to complete a task without help. The moderator avoids giving hints and records moments of difficulty.

Accessibility helps people with different abilities use a product. For example, good text contrast makes reading easier, and keyboard navigation lets people work without a mouse.

The completion rate shows the share of people who reach a useful outcome. Versions should be compared using the same definition of success.

Prioritisation helps a team choose what to do when time is limited. The team considers the value to the user and the work involved in building the change.

Iteration completes the test-and-improve cycle. After a test, the team fixes the most significant problem and checks the updated prototype with new participants."""),
    "kk": ("Өнім дизайнының негіздері", """Өнім дизайны адамдардың қажеттіліктерін зерттеуден басталады. Команда адамның мәселеге қандай жағдайда тап болатынын және оны қазір қалай шешетінін анықтайды.

Сұхбат жақында болған нақты жағдайларға сүйенеді. Ашық сұрақтар адамның не істегенін және неліктен солай таңдағанын түсінуге көмектеседі.

Пайдаланушы сценарийі қажеттілік пайда болған сәттен нәтижеге дейінгі әрекеттерді сипаттайды. Дизайнер адамның кідірген немесе шешімін өзгерткен тұстарын белгілейді.

Болжам байқалған мәселені күтілетін нәтижемен байланыстырады. Өзгерістің пайдасын қалай өлшеуге болатынын команда алдын ала анықтайды.

Прототип идеяны толық әзірлеуге дейін тексеруге мүмкіндік береді. Қағаз эскиз құрылымды бағалауға, ал интерактивті макет сценарийді басынан аяғына дейін өтуге көмектеседі.

Қолайлылық сынағында қатысушы тапсырманы өз бетінше орындайды. Бақылаушы кеңес бермей, қиындық туындаған сәттерді жазып отырады.

Қолжетімділік мүмкіндіктері әртүрлі адамдарға өнімді пайдалануға көмектеседі. Мысалы, жеткілікті контраст мәтінді оқуды жеңілдетеді, ал пернетақтамен басқару тінтуірсіз жұмыс істеуге мүмкіндік береді.

Аяқтау көрсеткіші пайдалы нәтижеге жеткен адамдар үлесін көрсетеді. Нұсқаларды салыстырғанда сәтті әрекеттің бірдей анықтамасын қолдану керек.

Басымдықты белгілеу шектеулі уақыт ішінде келесі қадамды таңдауға көмектеседі. Команда өзгерістің пайдаланушыға беретін пайдасын және оны іске асыруға кететін еңбекті бағалайды.

Итерация тексеру мен жетілдіру айналымын аяқтайды. Сынақтан кейін команда ең үлкен кедергіні түзетіп, жаңартылған прототипті қайта тексереді."""),
}
