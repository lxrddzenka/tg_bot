# smart_responder.py
import random


class SmartResponder:
    def __init__(self):
        self.knowledge_base = {
            'computer_advice': [
                'Регулярно чистите компьютер от пыли - это продлевает жизнь на 2-3 года.',
                'Обновляйте драйверы, особенно для видеокарты.',
                'Делайте резервное копирование важных данных раз в месяц.',
                'Установите хороший антивирус и регулярно сканируйте систему.',
                'Проверяйте температуру компонентов - перегрев главный враг.'
            ],
            'computer_facts': [
                'Первый компьютер весил 27 тонн и занимал целую комнату!',
                'SSD диск в 5-10 раз быстрее HDD.',
                'Современный процессор содержит миллиарды транзисторов.',
                'Windows 10 вышла в 2015 году, но до сих пор популярна.',
                'Компьютерная мышь была изобретена в 1968 году.'
            ],
            'gaming': [
                'Для игр важен не только процессор, но и видеокарта.',
                'SSD диск ускоряет загрузку игр в разы.',
                'Оптимально для игр - 16 ГБ оперативной памяти.',
                'Монитор с частотой 144 Гц даёт преимущество в шутерах.'
            ],
            'work': [
                'Для работы с офисными программами достаточно базового ПК.',
                'Работа с видео/графикой требует мощного процессора и много памяти.',
                'Для программирования важен быстрый процессор и SSD.'
            ]
        }

    def get_response_with_context(self, text, context, intent):
        """Генерация ответа с учётом контекста"""
        if context.get('topic') == 'computer_problem':
            return self.get_follow_up_response(text, context, intent)

        if 'компьютер' in text or 'ноутбук' in text or 'пк' in text:
            return self.get_computer_knowledge(text)

        if 'совет' in text or 'посоветуй' in text:
            return self.get_advice(text)

        return None

    def get_follow_up_response(self, text, context, intent):
        history = context.get('history', [])

        if any('диагност' in msg.get('text', '') for msg in history[-3:]):
            return random.choice([
                'Вы уже интересовались диагностикой. Хотите записаться?',
                'Диагностика - отличное решение. Я могу записать вас прямо сейчас.',
                'Так что насчёт диагностики? Это поможет точно определить проблему.'
            ])

        if any('перегрев' in msg.get('text', '') or 'греет' in msg.get('text', '') for msg in history[-3:]):
            return random.choice([
                'Мы уже говорили о перегреве. Чистка от пыли решит эту проблему!',
                'Помните про чистку компьютера? Это спасёт от перегрева.',
                'Перегрев - серьёзная проблема. Давайте запишем вас на чистку.'
            ])

        return None

    def get_computer_knowledge(self, text):
        if 'игра' in text or 'гейм' in text:
            return random.choice(self.knowledge_base['gaming'])
        if 'работ' in text or 'офис' in text:
            return random.choice(self.knowledge_base['work'])
        if 'факт' in text or 'интересн' in text:
            return random.choice(self.knowledge_base['computer_facts'])
        return random.choice(self.knowledge_base['computer_advice'])

    def get_advice(self, text):
        if 'компьютер' in text or 'пк' in text or 'ноутбук' in text:
            return random.choice(self.knowledge_base['computer_advice'])
        return 'Главный совет - не бойтесь задавать вопросы! Я всегда рад помочь.'