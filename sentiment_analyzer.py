# sentiment_analyzer.py
import random
import re


class SentimentAnalyzer:
    def __init__(self):
        self.positive_words = [
            'хорош', 'отличн', 'прекрасн', 'супер', 'класс', 'здоров',
            'рад', 'нравится', 'люблю', 'спасибо', 'отлично'
        ]
        self.negative_words = [
            'плох', 'ужасн', 'нервирует', 'бесит', 'злит', 'раздража',
            'недовол', 'жалоб', 'проблем', 'слом', 'не работа'
        ]

    def analyze(self, text):
        text_lower = text.lower()

        positive_count = sum(1 for word in self.positive_words if word in text_lower)
        negative_count = sum(1 for word in self.negative_words if word in text_lower)

        if negative_count > positive_count:
            return 'negative'
        elif positive_count > negative_count:
            return 'positive'
        else:
            return 'neutral'

    def get_response_by_sentiment(self, sentiment):
        if sentiment == 'negative':
            return random.choice([
                'Я вижу, вы расстроены. Давайте решим вашу проблему!',
                'Понимаю, это неприятно. Я помогу вам разобраться.',
                'Не переживайте, почти все проблемы решаемы!'
            ])
        elif sentiment == 'positive':
            return random.choice([
                'Отлично! Рад, что у вас хорошее настроение!',
                'Здорово! С хорошим настроением и работа спорится!'
            ])
        return None