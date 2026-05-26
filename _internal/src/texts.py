# SkillCraft – en_texts.py
from dataclasses import dataclass


@dataclass
class Mission:
    id: str
    en_text: str
    mode: str
    target_wpm: int
    xp_reward: int
    category: str
    difficulty: int
    ru_text: str | None = None


MISSIONS: list[Mission] = [
    Mission(
        id="intercept_01",
        en_text="At midnight a cold wind swept through the city streets. The agent retrieved a worn note from his pocket containing the rendezvous coordinates. The digits refused to leave his mind: sector four, grid delta, level three. He quickly typed the code into the secure terminal and transmitted the request to headquarters.",
        ru_text="В полночь холодный ветер пронесся по городским улицам. Агент достал из кармана изношенную записку с координатами встречи. Цифры не покидали его разум: сектор четыре, сетка дельта, уровень три. Он быстро ввел код в защищенный терминал и отправил запрос в штаб.",
        mode="mission",
        target_wpm=40,
        xp_reward=150,
        category="dialogue",
        difficulty=2,
    ),
    Mission(
        id="code_sprint_01",
        en_text='def calculate_metrics(data: list) -> dict:\n	if not data:\n		return {}\n	total = sum(data)\n	count = len(data)\n	average = total / count\n	maximum = max(data)\n	minimum = min(data)\n	variance = sum((x - average) ** 2 for x in data) / count\n	return {"total": total, "avg": average, "max": maximum, "min": minimum, "variance": variance}',
        ru_text='def calculate_metrics(data: list) -> dict:\n	if not data:\n		return {}\n	total = sum(data)\n	count = len(data)\n	average = total / count\n	maximum = max(data)\n	minimum = min(data)\n	variance = sum((x - average) ** 2 for x in data) / count\n	return {"total": total, "avg": average, "max": maximum, "min": minimum, "variance": variance}',
        mode="sprint",
        target_wpm=35,
        xp_reward=200,
        category="code",
        difficulty=3,
    ),
    Mission(
        id="article_01",
        en_text="Artificial intelligence is transforming approaches to education worldwide. Students now receive personalised learning plans while teachers gain powerful tools to track individual progress in real time. Technology enhances traditional instruction rather than replacing it, creating a richer and more adaptive environment for every learner.",
        ru_text="Искусственный интеллект трансформирует подходы к образованию по всему миру. Студенты теперь получают персонализированные учебные планы, а учителя получают мощные инструменты для отслеживания индивидуального прогресса в реальном времени. Технологии дополняют традиционное обучение, а не заменяют его, создавая более богатую и адаптивную среду для каждого ученика.",
        mode="mission",
        target_wpm=45,
        xp_reward=120,
        category="article",
        difficulty=2,
    ),
    Mission(
        id="survival_01",
        en_text='import asyncio\nimport aiohttp\n\nasync def fetch_data(url: str) -> dict:\n	async with aiohttp.ClientSession() as session:\n		async with session.get(url, timeout=30) as response:\n			if response.status == 200:\n				return await response.json()\n			return {"error": response.status}',
        ru_text='import asyncio\nimport aiohttp\n\nasync def fetch_data(url: str) -> dict:\n	async with aiohttp.ClientSession() as session:\n		async with session.get(url, timeout=30) as response:\n			if response.status == 200:\n				return await response.json()\n			return {"error": response.status}',
        mode="survival",
        target_wpm=30,
        xp_reward=180,
        category="code",
        difficulty=3,
    ),
    Mission(
        id="dialogue_01",
        en_text='"We are prepared to sign the agreement," said the director.\n"We need to review clause three one more time," replied the attorney.\n"Of course. I propose a fifteen-minute recess," the director responded.\n"Agreed. We will reconvene at half past three," she confirmed.',
        ru_text='"Мы готовы подписать соглашение," сказал директор.\n"Нам нужно еще раз пересмотреть пункт три," ответил адвокат.\n"Конечно. Я предлагаю пятнадцатиминутный перерыв," ответил директор.\n"Согласна. Мы возобновим в половине четвертого," подтвердила она.',
        mode="mission",
        target_wpm=38,
        xp_reward=130,
        category="dialogue",
        difficulty=2,
    ),
    Mission(
        id="sprint_news",
        en_text="A new technology park opened in the city today, uniting more than three hundred startups focused on artificial intelligence and robotics. The governor expressed confidence that the project will create thousands of jobs within the next two years and position the region as a leading innovation hub.",
        ru_text="Сегодня в городе открылся новый технопарк, объединивший более трехсот стартапов, ориентированных на искусственный интеллект и робототехнику. Губернатор выразил уверенность, что проект создаст тысячи рабочих мест в течение следующих двух лет и позиционирует регион как ведущий инновационный центр.",
        mode="sprint",
        target_wpm=50,
        xp_reward=160,
        category="article",
        difficulty=3,
    ),
    Mission(
        id="data_entry_01",
        en_text="Q1 Revenue: 1,245,890 USD | Growth: +12.4%\nQ2 Revenue: 1,389,200 USD | Growth: +11.5%\nQ3 Revenue: 1,520,750 USD | Growth: +9.5%\nQ4 Revenue: 1,678,900 USD | Growth: +10.4%\nAnnual Total: 5,834,740 USD | YoY Growth: +11.0%",
        ru_text="Доход за 1 квартал: 1,245,890 USD | Рост: +12.4%\nДоход за 2 квартал: 1,389,200 USD | Рост: +11.5%\nДоход за 3 квартал: 1,520,750 USD | Рост: +9.5%\nДоход за 4 квартал: 1,678,900 USD | Рост: +10.4%\nГодовой итог: 5,834,740 USD | Годовой рост: +11.0%",
        mode="mission",
        target_wpm=35,
        xp_reward=140,
        category="data",
        difficulty=2,
    ),
    Mission(
        id="survival_advanced",
        en_text="The primary objective is to establish a secure communication channel between the two endpoints without exposing the encryption keys to any third party. All data packets must be signed using the asymmetric algorithm and verified on receipt before processing begins.",
        ru_text="Основная цель - установить безопасный канал связи между двумя конечными точками, не подвергая ключи шифрования воздействию третьих лиц. Все пакеты данных должны быть подписаны с использованием асимметричного алгоритма и проверены при получении перед началом обработки.",
        mode="survival",
        target_wpm=45,
        xp_reward=220,
        category="article",
        difficulty=4,
    ),
    Mission(
        id="final_manifesto",
        en_text="We build tools that make people stronger. Every skill is a key to a new opportunity. The speed of thought and the speed of hands together define the master. Practice every day and the results will follow. There are no shortcuts - only the next ten minutes of deliberate effort.",
        ru_text="Мы создаем инструменты, которые делают людей сильнее. Каждый навык - это ключ к новой возможности. Скорость мысли и скорость рук вместе определяют мастера. Практикуйтесь каждый день, и результаты последуют. Нет коротких путей - только следующие десять минут осознанных усилий.",
        mode="mission",
        target_wpm=55,
        xp_reward=300,
        category="article",
        difficulty=5,
    ),
]

PRACTICE_TEXTS_RU: list[str] = [
    "Быстрая коричневая лиса перепрыгивает через ленивую собаку у речного берега.",
    "Программирование - это искусство превращать идеи в работающие программные системы.",
    "Каждый эксперт когда-то был новичком, который не сдавался на пути к цели.",
    "Скорость печати улучшается с каждой минутой сознательной практики.",
    "Клавиатура - это инструмент, открывающий двери в огромный цифровой мир.",
    "Точность важнее скорости, когда вы только начинаете осваивать ремесло.",
    "Сосредоточьтесь на точности, и скорость придет естественно со временем и практикой.",
    "Чистый читаемый код - это подарок каждому разработчику, который придет после вас.",
    "Структуры данных и алгоритмы являются фундаментом всей информатики.",
    "Последовательность в ежедневной практике превосходит случайные всплески интенсивных усилий каждый раз.",
]

PRACTICE_TEXTS_EN: list[str] = [
    "The quick brown fox jumps over the lazy dog near the river bank.",
    "Programming is the art of turning ideas into working software systems.",
    "Every expert was once a beginner who refused to give up on the goal.",
    "Typing speed improves with every minute of deliberate conscious practice.",
    "The keyboard is a tool that opens doors into the vast digital world.",
    "Precision matters more than speed when you are first learning the craft.",
    "Focus on accuracy and the speed will follow naturally over time with practice.",
    "Clean readable code is a gift to every developer who comes after you.",
    "Data structures and algorithms form the bedrock of all computer science.",
    "Consistency in daily practice beats occasional bursts of intense effort every time.",
]

CATEGORY_ICONS: dict[str, str] = {
    "code": "{}",
    "article": "§",
    "dialogue": '"',
    "data": "#",
}
