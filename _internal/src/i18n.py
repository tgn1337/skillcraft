# SkillCraft – i18n.py
"""
Система интернационализации (i18n) для многоязычной поддержки
"""

from __future__ import annotations

from typing import Optional

from translations import TRANSLATIONS


class I18n:
    """Менеджер для работы с переводами"""

    def __init__(self, default_language: str = "en"):
        self.current_language = default_language
        self.available_languages = list(TRANSLATIONS.keys())

    def get(self, key: str, *args, **kwargs) -> str:

        # Если ключ не найден, возвращаем сам ключ для debug
        if key not in TRANSLATIONS.get(self.current_language, {}):
            return key

        text = TRANSLATIONS[self.current_language][key]

        # Если есть аргументы для форматирования
        if args:
            return text.format(*args)
        if kwargs:
            return text.format(**kwargs)

        return text

    def set_language(self, language: str) -> bool:
        """Установить язык. Возвращает True если язык поддерживается."""
        if language in self.available_languages:
            self.current_language = language
            return True
        return False

    def get_language(self) -> str:
        """Получить текущий язык"""
        return self.current_language

    def get_languages(self) -> list[str]:
        """Получить список доступных языков"""
        return self.available_languages


# Глобальный экземпляр
i18n = I18n("en")
