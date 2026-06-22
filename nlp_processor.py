# nlp_processor.py
import re
import nltk
from nltk.corpus import stopwords


class NLPProcessor:
    def __init__(self):
        self.russian_stopwords = set(stopwords.words('russian'))

    def clear_phrase(self, phrase):
        """
        Очистка текста:
        1. Приведение к нижнему регистру
        2. Удаление лишних символов
        3. Нормализация пробелов
        """
        if not phrase:
            return ""

        # Приведение к нижнему регистру
        phrase = phrase.lower()

        # Оставляем только русские буквы, цифры, пробелы и базовые знаки
        pattern = r'[^а-яёa-z0-9\s\-\.\,\?\!]'
        phrase = re.sub(pattern, ' ', phrase)

        # Удаление лишних пробелов
        phrase = ' '.join(phrase.split())

        return phrase.strip()

    def fix_typos(self, phrase):
        """
        Исправление типичных опечаток
        """
        typos = {
            'привет': 'привет',
            'здраствуйте': 'здравствуйте',
            'здравствуйте': 'здравствуйте',
            'спосибо': 'спасибо',
            'помощ': 'помощь',
            'ремонт': 'ремонт',
            'компютер': 'компьютер',
            'комп': 'компьютер',
            'виндовс': 'windows',
            'диагнастика': 'диагностика',
            'установка': 'установка',
            'жесткий диск': 'жесткий диск',
            'замена': 'замена',
            'цена': 'цена',
            'стоимость': 'стоимость',
            'скидка': 'скидка',
            'гарантия': 'гарантия',
            'срочно': 'срочно',
            'сломался': 'сломался',
            'зависает': 'зависает',
            'шум': 'шум',
            'не работает': 'не работает',
            'не включается': 'не включается'
        }

        for mistake, correct in typos.items():
            if mistake in phrase:
                phrase = phrase.replace(mistake, correct)

        return phrase

    def levenshtein_distance(self, s1, s2):
        """Вычисление расстояния Левенштейна"""
        return nltk.edit_distance(s1, s2)

    def process_input(self, text):
        """Полная обработка входного текста"""
        # Очистка
        text = self.clear_phrase(text)
        # Исправление опечаток
        text = self.fix_typos(text)
        return text