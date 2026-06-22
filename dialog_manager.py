# dialog_manager.py - РАСШИРЕННАЯ ВЕРСИЯ

import os
import random
from nlp_processor import NLPProcessor


class DialogManager:
    def __init__(self, dataset_path='data/dialogues.txt'):
        self.nlp = NLPProcessor()
        self.dataset_path = dataset_path
        self.dialogues = []
        self.dialogues_index = {}
        self.load_dialogues()

    def load_dialogues(self):
        """Загрузка датасета диалогов"""
        if os.path.exists(self.dataset_path):
            with open(self.dataset_path, 'r', encoding='utf-8') as f:
                content = f.read()

            dialogues_str = content.split('\n\n')

            for dialogue_str in dialogues_str:
                lines = dialogue_str.strip().split('\n')
                if len(lines) >= 2:
                    question = lines[0].strip()
                    answer = lines[1].strip()
                    if question and answer:
                        if question.startswith('Q:'):
                            question = question[2:].strip()
                        if answer.startswith('A:'):
                            answer = answer[2:].strip()
                        self.dialogues.append([question, answer])

            print(f"Загружено {len(self.dialogues)} диалогов")
            self.build_index()

        else:
            print(f"Файл {self.dataset_path} не найден. Использую встроенный датасет.")
            self.build_default_dialogues()

    def build_default_dialogues(self):
        """Расширенный встроенный датасет"""
        default_dialogues = [
            # ===== ОСНОВНЫЕ ВОПРОСЫ =====
            ['компьютер не включается', 'Попробуйте проверить подключение к сети. Если не поможет, нужна диагностика.'],
            ['синий экран смерти', 'Это может быть проблема с драйверами или ОЗУ. Рекомендую диагностику.'],
            ['медленно работает', 'Возможно, проблема в жёстком диске или нехватке ОЗУ.'],
            ['компьютер шумит', 'Скорее всего, жесткий диск выходит из строя. Рекомендуем заменить.'],
            ['виндовс не загружается', 'Нужно переустановить Windows или восстановить загрузчик.'],
            ['компьютер зависает', 'Проверьте температуру процессора и состояние диска.'],
            ['сколько стоит диагностика', 'Диагностика стоит 500 рублей.'],
            ['нужен жесткий диск', 'У нас есть HDD 1ТБ за 4000 руб. и SSD 512ГБ за 5000 руб.'],
            ['хочу linux', 'Да, установим Linux Ubuntu или другую дистрибутив.'],

            # ===== ДОПОЛНИТЕЛЬНЫЕ ВОПРОСЫ =====
            ['ваши контакты', 'Мы находимся по адресу: ул. Компьютерная, д. 1. Телефон: +7 (999) 123-45-67'],
            ['работаете в выходные', 'Да, мы работаем ежедневно с 9:00 до 21:00.'],
            ['скидка для студентов', 'Для студентов скидка 10% на все услуги!'],
            ['срочный ремонт', 'Срочный выезд мастера - +500 руб. к стоимости.'],
            ['гарантия на работу', 'Даём гарантию до 12 месяцев на работы.'],
            ['замена блока питания', 'Замена блока питания - 800 руб.'],
            ['почистить от пыли', 'Чистка от пыли - 500 руб.'],
            ['замена термопасты', 'Замена термопасты - 700 руб.'],
            ['ремонт материнской платы', 'Ремонт материнской платы - от 3000 руб.'],
            ['не работает видеокарта', 'Диагностика видеокарты - 500 руб.'],
            ['добавить память', 'Замена ОЗУ - от 1000 руб.'],

            # ===== ОБЩИЕ ВОПРОСЫ =====
            ['как дела', 'Всё отлично! Готовы помочь с вашим компьютером!'],
            ['спасибо', 'Пожалуйста! Обращайтесь, если что-то понадобится.'],
            ['сколько времени займет ремонт', 'Обычно 1-2 часа, в зависимости от сложности.'],
            ['выезжаете на дом', 'Да, выезжаем по всему городу. Бесплатно!'],
            ['можно оплатить картой', 'Да, принимаем оплату картой, наличными и по безналичному расчёту.'],
            ['выдаете чек', 'Да, выдаём кассовый чек и гарантийный талон.'],
            ['есть лицензия', 'Да, у нас есть все необходимые лицензии и сертификаты.'],
            ['работаете с юридическими лицами', 'Да, работаем с организациями и ИП.'],
            ['срочный ремонт возможен', 'Да, возможен срочный выезд в течение 30 минут.'],

            # ===== ПРОБЛЕМЫ =====
            ['компьютер перезагружается', 'Проверьте блок питания и температуру процессора.'],
            ['пропадает изображение', 'Проверьте кабель и видеокарту.'],
            ['не работает мышь', 'Проверьте соединение или замените батарейки.'],
            ['не работает клавиатура', 'Проверьте подключение или замените батарейки.'],
            ['интернет пропадает', 'Проверьте сетевой кабель и настройки Wi-Fi.'],
            ['компьютер стал медленным', 'Нужна чистка системы и проверка диска.'],
            ['игры тормозят', 'Возможно, нужно обновить драйвер видеокарты.'],

            # ===== РАЗНОЕ =====
            ['как проверить температуру', 'Используйте программы HWMonitor или AIDA64.'],
            ['рекомендации по уходу', 'Регулярно чистите от пыли и меняйте термопасту.'],
            ['как часто чистить компьютер', 'Рекомендуется раз в 6-12 месяцев.'],
            ['лучший процессор для игр', 'Intel i7/i9 или AMD Ryzen 7/9 серии.'],
            ['какой диск выбрать', 'SSD - для скорости, HDD - для хранения данных.'],

            # ===== БЛАГОДАРНОСТИ =====
            ['спасибо за помощь', 'Пожалуйста! Обращайтесь, если нужна будет ещё помощь!'],
            ['выручили', 'Всегда рады помочь! Удачи с компьютером!'],
            ['отличный сервис', 'Спасибо за добрые слова! Надеемся на дальнейшее сотрудничество!'],
        ]

        # Добавляем случайные варианты вопросов
        additional_phrases = [
            ['комп не грузится', 'Проверьте загрузочный диск и настройки BIOS.'],
            ['синий экран при загрузке', 'Может быть проблема с драйверами или повреждение системы.'],
            ['завис на заставке', 'Попробуйте загрузиться в безопасном режиме.'],
            ['черный экран при включении', 'Проверьте питание и подключение монитора.'],
            ['компьютер гудит', 'Проверьте вентиляторы и блок питания.'],
            ['повышенный шум от системника', 'Возможно, нужно почистить от пыли или смазать вентиляторы.'],
            ['как купить', 'Приезжайте к нам или закажите на сайте.'],
            ['нужно восстановить данные', 'Восстановление данных - от 3000 руб.'],
            ['установить винду на новый диск', 'Установим Windows на новый диск - 1500 руб.'],
            ['есть ли скидки на диагностику', 'При заказе ремонта - диагностика бесплатно!'],
        ]

        self.dialogues = default_dialogues + additional_phrases
        print(f"Создано {len(self.dialogues)} встроенных диалогов")
        self.build_index()

    def build_index(self):
        """Построение индекса для быстрого поиска"""
        self.dialogues_index = {}

        for question, answer in self.dialogues:
            question_clean = self.nlp.process_input(question)
            if not question_clean:
                continue

            words = set(question_clean.split())
            for word in words:
                if len(word) < 3:
                    continue
                if word not in self.dialogues_index:
                    self.dialogues_index[word] = []
                # Добавляем вопрос вместе с ответом
                self.dialogues_index[word].append({
                    'question': question,
                    'answer': answer,
                    'question_clean': question_clean
                })

        # Ограничиваем количество ответов на слово
        for word in self.dialogues_index:
            if len(self.dialogues_index[word]) > 30:
                self.dialogues_index[word] = random.sample(self.dialogues_index[word], 30)

        print(f"Индекс построен для {len(self.dialogues_index)} слов")

    def find_answer(self, question):
        """Поиск ответа в датасете"""
        question_clean = self.nlp.process_input(question)
        if not question_clean:
            return None

        words = set(question_clean.split())
        candidates = []

        for word in words:
            if word in self.dialogues_index:
                candidates.extend(self.dialogues_index[word])

        if not candidates:
            return None

        # Удаление дубликатов
        seen = set()
        unique_candidates = []
        for item in candidates:
            key = item['question_clean']
            if key not in seen:
                seen.add(key)
                unique_candidates.append(item)

        # Поиск наиболее подходящего вопроса
        results = []
        for item in unique_candidates:
            q_clean = item['question_clean']
            if not q_clean:
                continue

            # Вычисление схожести
            distance = self.nlp.levenshtein_distance(question_clean, q_clean)
            max_len = max(len(question_clean), len(q_clean))
            if max_len > 0:
                similarity = 1 - (distance / max_len)
                results.append((similarity, item['answer']))

        if results:
            results.sort(key=lambda x: x[0], reverse=True)
            # Если есть хорошее совпадение (> 30%)
            if results[0][0] > 0.3:
                return results[0][1]

        return None

    def get_random_dialog(self, keyword=None):
        """Получить случайный диалог по ключевому слову"""
        if keyword and keyword in self.dialogues_index:
            return random.choice(self.dialogues_index[keyword])['answer']
        return None