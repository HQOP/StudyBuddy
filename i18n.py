"""StudyBuddy interface text and locale helpers."""

if __name__ == "__main__":
    from run_local import main

    raise SystemExit(main())

import re


LANGUAGES = {"ru": "Русский", "en": "English", "kk": "Қазақша"}
LOCALES = {"ru": "ru-RU", "en": "en-GB", "kk": "kk-KZ"}

# Russian source text | English | Kazakh
MESSAGES = """
К содержимому|Skip to content|Мазмұнға өту
Основное меню|Main menu|Негізгі мәзір
Подготовка|Study|Дайындық
Мои материалы|My materials|Материалдарым
Тарифы|Plans|Тарифтер
Открыть пример|Open example|Үлгіні ашу
Язык интерфейса|Interface language|Интерфейс тілі
Включить тёмную тему|Switch to dark theme|Қараңғы тақырыпты қосу
Включить светлую тему|Switch to light theme|Жарық тақырыпты қосу
Применить|Apply|Қолдану
Как начать|Getting started|Қалай бастау керек
Подготовка к экзаменам по вашим учебным материалам.|Exam preparation from your own study materials.|Өз оқу материалдарыңызбен емтиханға дайындық.
Из конспекта|From notes|Конспектіден
к экзамену|to exam day|емтиханға дейін
Загрузите конспект и получите материалы для повторения и самопроверки.|Upload your notes to create study aids and check your knowledge.|Конспектіңізді жүктеп, қайталауға және біліміңізді тексеруге арналған материалдар алыңыз.
Загрузить материал|Upload material|Материал жүктеу
Новый материал|New material|Жаңа материал
Загрузите файл или вставьте текст.|Upload a file or paste your notes.|Файл жүктеңіз немесе мәтін қойыңыз.
Текст материала может обрабатываться внешним сервисом.|An external service may process the text of your material.|Материал мәтінін сыртқы сервис өңдеуі мүмкін.
Способ добавления материала|How to add material|Материалды қосу тәсілі
Файл|File|Файл
Вставить текст|Paste text|Мәтін қою
Перетащите файл сюда|Drop a file here|Файлды осында сүйреп әкеліңіз
или выберите файл|or choose a file|немесе файлды таңдаңыз
PDF, DOCX, TXT · до 5 МБ|PDF, DOCX, TXT · up to 5 MB|PDF, DOCX, TXT · 5 МБ-қа дейін
Текст конспекта|Study notes|Конспект мәтіні
Вставьте конспект или фрагмент лекции…|Paste your notes or part of a lecture…|Конспектіні немесе дәріс үзіндісін қойыңыз…
Название (необязательно)|Title (optional)|Атауы (міндетті емес)
Подготовить|Prepare material|Материалды дайындау
Готовим материал…|Preparing your material…|Материал дайындалып жатыр…
Что получится|Study tools|Дайындық құралдары
Конспект|Summary|Конспект
Главное из материала|Key points from your material|Материалдың негізгі ойлары
Карточки|Flashcards|Карточкалар
До 10 карточек для повторения|Up to 10 flashcards for revision|Қайталауға арналған 10 карточкаға дейін
Тест|Quiz|Тест
До 8 вопросов с разбором|Up to 8 questions with explanations|Түсіндірмесі бар 8 сұраққа дейін
Чат по материалу|Chat with your notes|Материал бойынша чат
Ответы с цитатами из материала|Answers with quotes from the source|Материалдан дәйексөздері бар жауаптар
Открыть библиотеку|Browse library|Кітапхананы ашу
Демо-материал|Demo material|Үлгі материал
Конспекты, карточки и результаты тестов для этого браузера.|Summaries, flashcards and quiz results for this browser.|Осы браузердегі конспектілер, карточкалар және тест нәтижелері.
Добавить материал|Add material|Материал қосу
Ваших материалов пока нет|No materials yet|Материалдарыңыз әлі жоқ
Добавьте конспект или попробуйте демо ниже.|Add your notes or try the demo below.|Конспект қосыңыз немесе төмендегі үлгіні көріңіз.
Пример для знакомства|Try an example|Танысуға арналған үлгі
Предварительные тарифы и лимиты для пилота.|Proposed plans and limits for the pilot.|Пилотқа ұсынылатын тарифтер мен шектеулер.
Бесплатный|Free|Тегін
До 3 материалов в месяц|Up to 3 materials per month|Айына 3 материалға дейін
Начать подготовку|Start studying|Дайындықты бастау
/ месяц|/ month|/ ай
До 30 материалов в месяц|Up to 30 materials per month|Айына 30 материалға дейін
Что входит|What’s included|Тарифке не кіреді
Конспекты, карточки, тесты и чат по материалам. Для тех, кто готовится по нескольким предметам.|Summaries, flashcards, quizzes and chat. For studying several subjects.|Конспектілер, карточкалар, тесттер және материал бойынша чат. Бірнеше пәнге дайындалатындарға арналған.
Группы и вузы|Groups and universities|Топтар мен ЖОО
По договорённости|Custom pricing|Келісім бойынша
Условия для групп|Group plan details|Топтарға арналған шарттар
Стоимость и лимиты обсуждаются с учётом числа участников и объёма материалов.|Pricing and limits depend on the number of learners and volume of materials.|Баға мен шектеулер қатысушы саны мен материал көлеміне қарай келісіледі.
Ошибка {code}|Error {code}|{code} қатесі
Вернуться к подготовке|Back to study|Дайындыққа оралу
Текст|Text|Мәтін
Чат|Chat|Чат
Источник|Source|Дереккөз
Удалить материал|Delete material|Материалды жою
{count} слов|{count} words|{count} сөз
Краткий конспект|Study summary|Қысқаша конспект
Главные мысли с указанием источника.|Key ideas with references to the source.|Дереккөзі көрсетілген негізгі ойлар.
Карточки для повторения|Revision flashcards|Қайталау карточкалары
Попробуйте ответить, затем откройте карточку.|Try to answer, then reveal the card.|Жауап беріп көріңіз, содан кейін карточканы ашыңыз.
{current} из {total}|{current} of {total}|{total} ішінен {current}
Показать ответ|Show answer|Жауапты көрсету
Назад|Back|Артқа
Дальше|Next|Келесі
Для карточек нужно больше связного текста.|Flashcards need more connected text.|Карточкалар үшін мағыналы мәтін көбірек қажет.
Тест по материалу|Quiz on your material|Материал бойынша тест
Выберите один ответ на каждый вопрос.|Choose one answer for each question.|Әр сұраққа бір жауап таңдаңыз.
Для теста нужно несколько разных фрагментов. Добавьте более подробный конспект.|A quiz needs several different passages. Add more detailed notes.|Тестке бірнеше түрлі үзінді қажет. Толығырақ конспект қосыңыз.
Правильных ответов|Correct answers|Дұрыс жауаптар
Пройти ещё раз|Try again|Қайта өту
Стоит повторить|Review these passages|Мына үзінділерді қайталаңыз
Ваш ответ|Your answer|Сіздің жауабыңыз
Правильный ответ|Correct answer|Дұрыс жауап
Проверить ответы|Check answers|Жауаптарды тексеру
Спросите о материале. Ответ будет опираться на его текст.|Ask about the material. Answers are based on its text.|Материал туралы сұраңыз. Жауап оның мәтініне сүйенеді.
Диалог|Conversation|Әңгіме
Разделы материала|Material sections|Материал бөлімдері
Начните с термина из конспекта или спросите, о чём материал.|Start with a term from your notes or ask what the material is about.|Конспектідегі терминнен бастаңыз немесе материал не туралы екенін сұраңыз.
О чём этот материал?|What is this material about?|Бұл материал не туралы?
Вопрос по материалу|Question about the material|Материал туралы сұрақ
Ваш вопрос по материалу|Ask a question|Сұрағыңызды жазыңыз
Отправить|Send|Жіберу
Текст источника|Source text|Дереккөз мәтіні
Фрагменты, на которые ссылаются конспект, тест и чат.|Passages cited by the summary, quiz and chat.|Конспект, тест және чат сілтеме жасаған үзінділер.
Фрагмент {number}|Passage {number}|{number}-үзінді
Страница {number}|Page {number}|{number}-бет
Обычный поиск нашёл следующие фрагменты.|Basic search found these passages.|Қарапайым іздеу мына үзінділерді тапты.
Цитаты из материала|Quotes from your material|Материалдан дәйексөздер
В материале не нашлось ответа. Попробуйте назвать конкретную тему или термин.|The material doesn’t contain an answer. Try naming a specific topic or term.|Материалда жауап табылмады. Нақты тақырыпты немесе терминді атап көріңіз.
Ответы временно недоступны. Попробуйте ещё раз чуть позже.|Answers are temporarily unavailable. Try again shortly.|Жауаптар уақытша қолжетімсіз. Сәл кейінірек қайталап көріңіз.
Материал подготовлен в упрощённом режиме.|Your material was prepared in basic mode.|Материал жеңілдетілген режимде дайындалды.
Материал удалён.|Material deleted.|Материал жойылды.
Обновите страницу и повторите действие.|Refresh the page and try again.|Бетті жаңартып, әрекетті қайталаңыз.
Выберите ответ на каждый вопрос.|Choose an answer for every question.|Әр сұраққа жауап таңдаңыз.
Один из ответов недоступен. Откройте тест ещё раз.|One of the answers is invalid. Reopen the quiz.|Жауаптардың бірі жарамсыз. Тестті қайта ашыңыз.
Введите вопрос длиной от 2 до 500 символов.|Enter a question between 2 and 500 characters.|2 мен 500 таңба аралығындағы сұрақ енгізіңіз.
В тексте мало связных фрагментов. Добавьте несколько предложений.|The text has too few usable passages. Add a few sentences.|Мәтінде мағыналы үзінді аз. Бірнеше сөйлем қосыңыз.
В этом браузере уже есть {limit} материалов. Удалите один из библиотеки.|This browser already has {limit} materials. Remove one from your library.|Бұл браузерде {limit} материал бар. Кітапханадан біреуін жойыңыз.
Этот PDF защищён паролем. Загрузите открытую копию.|This PDF is password protected. Upload an unlocked copy.|Бұл PDF құпиясөзбен қорғалған. Қорғалмаған көшірмесін жүктеңіз.
В PDF больше {limit} страниц. Разделите его на части.|The PDF has more than {limit} pages. Split it into smaller files.|PDF файлы {limit} беттен асады. Оны бірнеше бөлікке бөліңіз.
Не удалось прочитать PDF. Проверьте файл или вставьте текст вручную.|Couldn’t read the PDF. Check the file or paste the text.|PDF файлын оқу мүмкін болмады. Файлды тексеріңіз немесе мәтінді қойыңыз.
В документе слишком много текста. Сохраните его часть отдельным файлом.|The document contains too much text. Save part of it as a separate file.|Құжатта мәтін тым көп. Бір бөлігін жеке файлға сақтаңыз.
Не удалось прочитать DOCX. Пересохраните документ или вставьте текст вручную.|Couldn’t read the DOCX file. Save it again or paste the text.|DOCX файлын оқу мүмкін болмады. Құжатты қайта сақтаңыз немесе мәтінді қойыңыз.
Не удалось прочитать TXT. Сохраните его в UTF-8 или вставьте текст вручную.|Couldn’t read the TXT file. Save it as UTF-8 or paste the text.|TXT файлын оқу мүмкін болмады. Оны UTF-8 пішімінде сақтаңыз немесе мәтінді қойыңыз.
Поддерживаются файлы PDF, DOCX и TXT.|PDF, DOCX and TXT are supported.|PDF, DOCX және TXT файлдары қолдау табады.
Файл больше 5 МБ. Загрузите файл меньшего размера.|The file exceeds 5 MB. Upload a smaller file.|Файл 5 МБ-тан үлкен. Кішірек файл жүктеңіз.
Этот файл пуст. Выберите файл с текстом.|The file is empty. Choose a file that contains text.|Файл бос. Мәтіні бар файл таңдаңыз.
Загрузите файл или вставьте конспект.|Upload a file or paste your notes.|Файл жүктеңіз немесе конспектіңізді қойыңыз.
Текст длиннее 60 000 символов. Разделите конспект на части.|The text exceeds 60,000 characters. Split it into parts.|Мәтін 60 000 таңбадан асады. Конспектіні бірнеше бөлікке бөліңіз.
В материале больше 60 000 символов. Загрузите одну его часть.|The material exceeds 60,000 characters. Upload a smaller section.|Материал 60 000 таңбадан асады. Бір бөлігін жүктеңіз.
В PDF нет текстового слоя. Скопируйте текст или распознайте скан перед загрузкой.|This PDF has no text layer. Copy the text or run text recognition before uploading.|PDF файлында мәтіндік қабат жоқ. Жүктемес бұрын мәтінді көшіріңіз немесе сканды танытыңыз.
Для подготовки нужно хотя бы {limit} слов.|At least {limit} words are needed to prepare study tools.|Дайындық үшін кемінде {limit} сөз керек.
Запрос слишком большой. Максимальный размер файла — 5 МБ.|The request is too large. The file limit is 5 MB.|Сұрау тым үлкен. Файл көлемі 5 МБ-тан аспауы керек.
Этот материал или страница недоступны.|This material or page is unavailable.|Бұл материал немесе бет қолжетімсіз.
Выберите файл с конспектом.|Choose a file containing your notes.|Конспектісі бар файлды таңдаңыз.
Добавляйте по одному файлу.|Add one file at a time.|Бір уақытта бір файл қосыңыз.
Вставьте текст конспекта.|Paste your study notes.|Конспект мәтінін қойыңыз.
Карточка {current} из {total}|Card {current} of {total}|{total} ішінен {current}-карточка
Ищу в материале…|Searching the material…|Материалдан іздеп жатырмын…
Запрос не удалось обработать. Попробуйте ещё раз.|Couldn’t process the request. Try again.|Сұрауды өңдеу мүмкін болмады. Қайта көріңіз.
Сервис не ответил. Проверьте соединение и отправьте вопрос ещё раз.|The service didn’t reply. Check your connection and send the question again.|Сервис жауап бермеді. Байланысты тексеріп, сұрақты қайта жіберіңіз.
Удалить материал вместе с результатами теста?|Delete this material and its quiz results?|Материал мен оның тест нәтижелерін жоясыз ба?
"""

TRANSLATIONS = {source: {"en": english, "kk": kazakh} for source, english, kazakh in
                (line.split("|") for line in MESSAGES.strip().splitlines())}


def translate(language, message, **values):
    return TRANSLATIONS.get(message, {}).get(language, message).format(**values)


def source_label(language, label):
    match = re.fullmatch(r"(Страница|Фрагмент) (\d+)", label)
    if not match:
        return label
    return translate(language, match[1] + " {number}", number=match[2])
