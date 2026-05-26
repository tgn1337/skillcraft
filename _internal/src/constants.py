"""Global constants for SkillCraft."""

# Gameplay
XP_PER_LEVEL = 500
MAX_SAVED_SESSIONS = 100
MAX_CHAR_TIME_HISTORY = 200

# Keyboard rendering
KEY_UNIT = 46  # пикселей на одну "единицу" клавиши (например, Tab = 1.5 юнита)
KEY_HEIGHT = 38  # ключ высоты в пикселях
KEY_GAP = 4  # интервал между клавишами в пикселях
ROW_STRIDE = 42  # пикселей между рядами клавиатуры
PRESSED_KEY_FADE_TIME = 0.25  # секунды для анимации нажатой клавиши

# UI
KEYBOARD_ROWS_COUNT = 5
WPM_SAMPLE_SIZE = 20  # как много последних символов учитывать для расчёта текущего WPM
STORY_DISPLAY_TIME = 3.5  # секунд для отображения каждой истории в цикле на экране результатов

# Session tracking
MIN_SESSION_DURATION = 5  # секунд для учёта сессии в статистике (избегаем случайных запусков)
MAX_SESSION_DURATION = 600  # секунд для ограничения продолжительности сессии (избегаем зависаний)
