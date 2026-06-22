# bot_smart.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
import logging
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext, CallbackQueryHandler

from config import BOT_CONFIG
from nlp_processor import NLPProcessor
from intent_classifier import IntentClassifier
from dialog_manager import DialogManager
from sales_manager import SalesManager

logger = logging.getLogger(__name__)


class SmartBot:
    def __init__(self, token):
        self.token = token
        self.nlp = NLPProcessor()
        self.classifier = IntentClassifier()
        self.dialog_manager = DialogManager()
        self.sales_manager = SalesManager()
        self.user_sessions = {}

        self.updater = Updater(token, use_context=True)
        self.dispatcher = self.updater.dispatcher
        self.setup_handlers()

    def setup_handlers(self):
        self.dispatcher.add_handler(CommandHandler("start", self.start))
        self.dispatcher.add_handler(CommandHandler("help", self.help_command))
        self.dispatcher.add_handler(CommandHandler("services", self.services_command))
        self.dispatcher.add_handler(CommandHandler("prices", self.prices_command))
        self.dispatcher.add_handler(CommandHandler("contacts", self.contacts_command))
        self.dispatcher.add_handler(CommandHandler("menu", self.menu_command))
        self.dispatcher.add_handler(CommandHandler("cancel", self.cancel_command))
        self.dispatcher.add_handler(CallbackQueryHandler(self.button_callback))
        self.dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, self.handle_message))

        logger.info("Обработчики настроены")

    def get_session(self, user_id):
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'services': [],
                'message_count': 0,
                'awaiting_confirmation': False,
                'stage': 'greeting',
                'has_ordered': False,
                'last_response': None,
                'consecutive_unknown': 0,
                'last_service_offered': None
            }
        return self.user_sessions[user_id]

    def get_main_menu_keyboard(self):
        keyboard = [
            [InlineKeyboardButton("🔧 Услуги", callback_data='services')],
            [InlineKeyboardButton("💰 Цены", callback_data='prices')],
            [InlineKeyboardButton("📞 Контакты", callback_data='contacts')],
            [InlineKeyboardButton("❓ Помощь", callback_data='help')]
        ]
        return InlineKeyboardMarkup(keyboard)

    def get_back_keyboard(self):
        return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Главное меню", callback_data='main_menu')]])

    def get_service_keyboard(self):
        keyboard = [
            [InlineKeyboardButton("✅ Да, записаться", callback_data='order')],
            [InlineKeyboardButton("❌ Нет, спасибо", callback_data='cancel_order')],
            [InlineKeyboardButton("🔙 Назад", callback_data='main_menu')]
        ]
        return InlineKeyboardMarkup(keyboard)

    def start(self, update: Update, context: CallbackContext):
        user_id = update.effective_user.id
        session = self.get_session(user_id)
        session['stage'] = 'greeting'
        session['message_count'] = 0
        session['services'] = []
        session['has_ordered'] = False
        session['awaiting_confirmation'] = False
        session['consecutive_unknown'] = 0

        welcome_text = (
            "👋 Привет! Я PC-Доктор!\n\n"
            "Расскажите, как у вас дела? Чем занимаетесь?\n"
            "Если нужна помощь с компьютером - просто скажите!"
        )
        update.message.reply_text(welcome_text, reply_markup=self.get_main_menu_keyboard())

    def menu_command(self, update: Update, context: CallbackContext):
        user_id = update.effective_user.id
        session = self.get_session(user_id)
        session['stage'] = 'talking'
        session['services'] = []
        session['awaiting_confirmation'] = False

        if update.message:
            update.message.reply_text("🔵 Главное меню:", reply_markup=self.get_main_menu_keyboard())
        elif update.callback_query:
            update.callback_query.edit_message_text("🔵 Главное меню:", reply_markup=self.get_main_menu_keyboard())

    def help_command(self, update: Update, context: CallbackContext):
        text = (
            "🤖 Команды:\n"
            "/start - начать заново\n"
            "/menu - главное меню\n"
            "/services - список услуг\n"
            "/prices - цены\n"
            "/contacts - контакты\n"
            "/cancel - отменить запись\n\n"
            "Или просто напишите 'отмени запись'"
        )
        if update.message:
            update.message.reply_text(text, reply_markup=self.get_back_keyboard())
        elif update.callback_query:
            update.callback_query.edit_message_text(text, reply_markup=self.get_back_keyboard())

    def services_command(self, update: Update, context: CallbackContext):
        text = (
            "🛠 Наши услуги:\n\n"
            "1️⃣ Диагностика - 500 руб.\n"
            "2️⃣ Замена HDD/SSD - от 1500 руб.\n"
            "3️⃣ Установка ОС - от 1000 руб.\n"
            "4️⃣ Чистка от пыли - 500 руб.\n"
            "5️⃣ Ремонт МП - от 3000 руб.\n\n"
            "Напишите, что вас интересует, или нажмите кнопку."
        )
        keyboard = [
            [InlineKeyboardButton("📋 Все услуги", callback_data='show_services')],
            [InlineKeyboardButton("🔙 Назад", callback_data='main_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        if update.message:
            update.message.reply_text(text, reply_markup=reply_markup)
        elif update.callback_query:
            update.callback_query.edit_message_text(text, reply_markup=reply_markup)

    def prices_command(self, update: Update, context: CallbackContext):
        text = (
            "💰 Цены:\n\n"
            "Диагностика - 500 руб.\n"
            "Замена HDD/SSD - от 1500 руб.\n"
            "Установка ОС - от 1000 руб.\n"
            "Чистка от пыли - 500 руб.\n"
            "Ремонт МП - от 3000 руб.\n\n"
            "🔥 При заказе 2 услуг - скидка 10%!"
        )
        if update.message:
            update.message.reply_text(text, reply_markup=self.get_back_keyboard())
        elif update.callback_query:
            update.callback_query.edit_message_text(text, reply_markup=self.get_back_keyboard())

    def contacts_command(self, update: Update, context: CallbackContext):
        text = (
            "📞 Контакты:\n\n"
            "📍 г. Москва, ул. Компьютерная, д. 1\n"
            "📱 +7 (999) 123-45-67\n"
            "🕒 Пн-Вс 9:00-21:00"
        )
        if update.message:
            update.message.reply_text(text, reply_markup=self.get_back_keyboard())
        elif update.callback_query:
            update.callback_query.edit_message_text(text, reply_markup=self.get_back_keyboard())

    def cancel_command(self, update: Update, context: CallbackContext):
        """Отмена записи (команда /cancel)"""
        user_id = update.effective_user.id
        session = self.get_session(user_id)

        if not session['services']:
            update.message.reply_text("У вас нет активной записи на услугу.", reply_markup=self.get_back_keyboard())
            return

        session['services'] = []
        session['awaiting_confirmation'] = False
        session['has_ordered'] = False
        update.message.reply_text("✅ Запись отменена. Если передумаете - напишите!",
                                  reply_markup=self.get_back_keyboard())

    def button_callback(self, update: Update, context: CallbackContext):
        query = update.callback_query
        query.answer()

        user_id = update.effective_user.id
        session = self.get_session(user_id)
        data = query.data

        if data == 'main_menu':
            session['stage'] = 'talking'
            session['awaiting_confirmation'] = False
            query.edit_message_text("🔵 Главное меню:", reply_markup=self.get_main_menu_keyboard())
            return

        if data == 'show_services':
            text = (
                "📋 Все услуги:\n\n"
                "1️⃣ Диагностика - 500 руб.\n"
                "2️⃣ Замена HDD/SSD - от 1500 руб.\n"
                "3️⃣ Установка ОС - от 1000 руб.\n"
                "4️⃣ Чистка от пыли - 500 руб.\n"
                "5️⃣ Ремонт МП - от 3000 руб.\n\n"
                "Напишите название услуги, чтобы записаться."
            )
            keyboard = [
                [InlineKeyboardButton("🔧 Диагностика", callback_data='service_diagnostics')],
                [InlineKeyboardButton("💾 Замена диска", callback_data='service_hdd_replacement')],
                [InlineKeyboardButton("🖥 Установка ОС", callback_data='service_os_install')],
                [InlineKeyboardButton("🧹 Чистка", callback_data='service_cleaning')],
                [InlineKeyboardButton("🔧 Ремонт МП", callback_data='service_motherboard_repair')],
                [InlineKeyboardButton("🔙 Назад", callback_data='main_menu')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            query.edit_message_text(text, reply_markup=reply_markup)
            return

        if data.startswith('service_'):
            service_key = data.replace('service_', '')
            session['services'] = [service_key]
            session['awaiting_confirmation'] = True

            service_map = {
                'diagnostics': ('Диагностика компьютера', '500 руб.'),
                'hdd_replacement': ('Замена HDD/SSD', 'от 1500 руб.'),
                'os_install': ('Установка ОС', 'от 1000 руб.'),
                'cleaning': ('Чистка от пыли', '500 руб.'),
                'motherboard_repair': ('Ремонт материнской платы', 'от 3000 руб.')
            }

            if service_key in service_map:
                name, price = service_map[service_key]
                text = (
                    f"✅ Вы выбрали {name}.\n\n"
                    f"💰 Стоимость: {price}\n\n"
                    "Хотите записаться?"
                )
                query.edit_message_text(text, reply_markup=self.get_service_keyboard())
            return

        if data == 'order':
            if session['services']:
                services_str = ', '.join(session['services'])
                text = (
                    f"✅ Записываю вас на: {services_str}\n\n"
                    "Скоро с вами свяжется менеджер.\n"
                    "Ожидайте звонок в течение 15 минут.\n\n"
                    "Чтобы отменить запись, напишите /cancel"
                )
                session['awaiting_confirmation'] = False
                session['has_ordered'] = True
                session['stage'] = 'talking'
                query.edit_message_text(text, reply_markup=self.get_back_keyboard())
            else:
                query.edit_message_text("Вы ещё не выбрали услугу.", reply_markup=self.get_back_keyboard())
            return

        if data == 'cancel_order':
            session['services'] = []
            session['awaiting_confirmation'] = False
            query.edit_message_text("✅ Запись отменена.", reply_markup=self.get_back_keyboard())
            return

        if data == 'services':
            self.services_command(update, context)
        elif data == 'prices':
            self.prices_command(update, context)
        elif data == 'contacts':
            self.contacts_command(update, context)
        elif data == 'help':
            self.help_command(update, context)

    def handle_message(self, update: Update, context: CallbackContext):
        user_id = update.effective_user.id
        session = self.get_session(user_id)
        text = update.message.text.lower().strip()
        session['message_count'] += 1

        # === 1. КОМАНДЫ ===
        if text in ['меню', 'главное меню', 'назад']:
            self.menu_command(update, context)
            return

        # === 2. ОТМЕНА ЗАПИСИ (обрабатываем ДО всего) ===
        if any(phrase in text for phrase in
               ['отмени запись', 'отменить запись', 'отмена записи', 'как отменить запись']):
            if session['services']:
                session['services'] = []
                session['awaiting_confirmation'] = False
                session['has_ordered'] = False
                update.message.reply_text(
                    "✅ Запись отменена. Если передумаете - напишите!",
                    reply_markup=self.get_back_keyboard()
                )
            else:
                update.message.reply_text(
                    "У вас нет активной записи на услугу.",
                    reply_markup=self.get_back_keyboard()
                )
            return

        # === 3. ЗАПРОС УСЛУГ ===
        if any(phrase in text for phrase in ['услуг', 'покажи услуги', 'список услуг']):
            self.services_command(update, context)
            return

        # === 4. ВОПРОС "ЧТО ТЫ УМЕЕШЬ" ===
        if any(phrase in text for phrase in ['что умеешь', 'что можешь', 'ты умеешь', 'ты можешь']):
            response = (
                "🛠 Я умею помогать с компьютерами:\n\n"
                "• Диагностика проблем - 500 руб.\n"
                "• Чистка от пыли - 500 руб.\n"
                "• Замена комплектующих - от 1500 руб.\n"
                "• Установка Windows - от 1000 руб.\n"
                "• Ремонт материнских плат - от 3000 руб.\n\n"
                "А ещё я люблю просто поболтать! 😊\n"
                "Что вас интересует?"
            )
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 5. ВОПРОС "ЧТО МОЖЕШЬ ПОСОВЕТОВАТЬ" ===
        if any(phrase in text for phrase in ['посоветовать', 'совет', 'рекоменд']):
            response = (
                "💡 Я могу посоветовать:\n\n"
                "1️⃣ Регулярно чистить компьютер от пыли (раз в 6 месяцев)\n"
                "2️⃣ Проверять температуру процессора\n"
                "3️⃣ Делать резервное копирование данных\n"
                "4️⃣ Обновлять драйверы\n"
                "5️⃣ Установить хороший антивирус\n\n"
                "Если есть конкретная проблема - расскажите!"
            )
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 6. ВОПРОС "ЧЕМ ЗАНИМАЕШЬСЯ" / "ЧТО ДЕЛАЕШЬ" ===
        if any(phrase in text for phrase in ['чем занимаешься', 'что делаешь', 'чем занят']):
            response = random.choice([
                'Общаюсь с вами и помогаю с компьютерами! 😊\n'
                'А у вас какие планы?',
                'Я здесь, чтобы помочь вам с компьютером!\n'
                'Расскажите, что вас интересует?'
            ])
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 7. ВОПРОС "ЧТО С МОИМ КОМПЬЮТЕРОМ" ===
        if any(phrase in text for phrase in ['что с компьютером', 'что с пк', 'что с моим']):
            response = (
                "🔍 Чтобы понять, что с компьютером, нужно провести диагностику.\n\n"
                "Расскажите подробнее:\n"
                "• Он тормозит?\n"
                "• Перегревается?\n"
                "• Не включается?\n"
                "• Издаёт шум?\n\n"
                "Опишите проблему, и я помогу!"
            )
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 8. ВОПРОС О ВРЕМЕНИ РЕМОНТА ===
        if any(phrase in text for phrase in ['сколько времени', 'сколько займет', 'по времени', 'какой срок']):
            response = (
                "⏱ Сроки выполнения работ:\n\n"
                "• Диагностика - 30-60 минут\n"
                "• Чистка от пыли - 1-2 часа\n"
                "• Установка ОС - 1-2 часа\n"
                "• Замена диска - 1-2 часа\n"
                "• Ремонт МП - 2-4 часа (сложные случаи - до 1 дня)\n\n"
                "Срочный ремонт - от 30 минут (доплата 500 руб.)\n"
                "Какая услуга вас интересует?"
            )
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 9. "НЕ ВАЖНО" ===
        if text in ['не важно', 'неважно']:
            update.message.reply_text(
                'Хорошо! Если передумаете - я здесь.',
                reply_markup=self.get_back_keyboard()
            )
            return

        # === 10. ПОДТВЕРЖДЕНИЕ ЗАПИСИ ===
        if session.get('awaiting_confirmation'):
            if any(word in text for word in ['да', 'конечно', 'хочу', 'записаться', 'да,', 'да ']):
                if session['services']:
                    services_str = ', '.join(session['services'])
                    response = (
                        f"✅ Отлично! Записываю вас на: {services_str}\n\n"
                        "Скоро с вами свяжется менеджер.\n"
                        "Ожидайте звонок в течение 15 минут.\n\n"
                        "Чтобы отменить запись, напишите /cancel"
                    )
                    session['awaiting_confirmation'] = False
                    session['has_ordered'] = True
                    session['stage'] = 'talking'
                    update.message.reply_text(response, reply_markup=self.get_back_keyboard())
                    return
            elif any(word in text for word in ['нет', 'не надо', 'не хочу', 'не нужно']):
                session['awaiting_confirmation'] = False
                session['stage'] = 'talking'
                session['services'] = []
                update.message.reply_text('Хорошо! Если передумаете - напишите.', reply_markup=self.get_back_keyboard())
                return
            else:
                update.message.reply_text('Пожалуйста, ответьте "Да" или "Нет".')
                return

        # === 11. ПРОВЕРКА НА ОСМЫСЛЕННОСТЬ ===
        if len(text) < 2 or not any(c.isalpha() for c in text):
            session['consecutive_unknown'] += 1
            if session['consecutive_unknown'] >= 2:
                update.message.reply_text("Извините, я не понял. Попробуйте написать что-то понятное. 😊")
                return
            update.message.reply_text("Простите, не расслышал. Повторите, пожалуйста.")
            return
        else:
            session['consecutive_unknown'] = 0

        # === 12. ПРОЩАНИЕ ===
        if 'покажи' not in text:
            if any(word in text for word in ['пока', 'до свидания', 'до встречи', 'счастливо']):
                session['stage'] = 'closing'
                update.message.reply_text(random.choice([
                    'До свидания! Рад был пообщаться! 😊',
                    'Пока! Заходите ещё!',
                    'До встречи! Если что-то понадобится - я здесь.'
                ]))
                return

        # === 13. БЛАГОДАРНОСТЬ ===
        if any(word in text for word in ['спасибо', 'благодарю']):
            session['stage'] = 'talking'
            update.message.reply_text(random.choice([
                'Пожалуйста! Всегда рад помочь! 😊',
                'Обращайтесь! Удачи!'
            ]), reply_markup=self.get_back_keyboard())
            return

        # === 14. "НИЧЕГО" ===
        if text in ['ничего', 'нечего', 'не знаю']:
            update.message.reply_text('Хорошо! Если что-то понадобится - я здесь.',
                                      reply_markup=self.get_back_keyboard())
            return

        # === 15. "ХОЧУ ЗАПИСАТЬСЯ" ===
        if any(word in text for word in ['хочу записаться', 'записаться']):
            if session['services']:
                session['awaiting_confirmation'] = True
                services_str = ', '.join(session['services'])
                update.message.reply_text(
                    f"Вы хотите записаться на: {services_str}\n\n"
                    "Подтвердите запись - напишите 'Да' или 'Нет'."
                )
                return
            else:
                update.message.reply_text(
                    "Сначала выберите услугу. Напишите, что вас интересует,\n"
                    "или нажмите /services для просмотра списка."
                )
                return

        # === 16. ВОПРОСЫ О ПОГОДЕ ===
        if any(word in text for word in ['погода', 'дождь', 'солнце', 'ветер']):
            update.message.reply_text(
                "🌤 Я не знаю прогноз погоды, но могу помочь с компьютером! 😊\n"
                "Расскажите, что случилось с вашим ПК?",
                reply_markup=self.get_back_keyboard()
            )
            return

        # === 17. ПРОВЕРКА НА КОМПЬЮТЕРНЫЕ ЗАПРОСЫ ===
        computer_keywords = [
            'компьютер', 'ноутбук', 'пк', 'системник',
            'проблем', 'сломал', 'перегрев', 'греет', 'шум', 'тормоз', 'завис', 'медлен',
            'чистк', 'пыл', 'диагност', 'ремонт', 'замен', 'установк',
            'виндовс', 'windows', 'почист', 'помощ', 'помоги', 'мп', 'материн',
            'процессор', 'видеокарт'
        ]

        is_computer = any(word in text for word in computer_keywords)

        if is_computer:
            session['stage'] = 'service'
            response, show_buttons = self.handle_computer_request(text, session)
            if response:
                if show_buttons:
                    update.message.reply_text(response, reply_markup=self.get_service_keyboard())
                else:
                    update.message.reply_text(response, reply_markup=self.get_back_keyboard())
                return

        # === 18. "ЧТО МЫ МОЖЕМ ОБСУДИТЬ" ===
        if any(phrase in text for phrase in ['что можем обсудить', 'что обсудить']):
            response = (
                "💬 Мы можем обсудить:\n\n"
                "• Ваши проблемы с компьютером\n"
                "• Вопросы по ремонту\n"
                "• Выбор комплектующих\n"
                "• Просто поговорить о жизни\n\n"
                "Что вам ближе?"
            )
            update.message.reply_text(response, reply_markup=self.get_back_keyboard())
            return

        # === 19. ЕСТЕСТВЕННЫЙ ДИАЛОГ ===
        response = self.get_dialog_response(text, session)
        update.message.reply_text(response, reply_markup=self.get_back_keyboard())
        session['stage'] = 'talking'

    def handle_computer_request(self, text, session):
        """Обработка запросов о компьютере"""

        # === "КАКОЙ ПРОЦЕССОР ВЫБРАТЬ" ===
        if 'процессор' in text and ('какой' in text or 'выбрать' in text):
            if 'игр' in text:
                return (
                    "💻 Для игр рекомендую:\n\n"
                    "• Бюджетный: AMD Ryzen 5 5600X или Intel i5-12400F\n"
                    "• Средний: AMD Ryzen 7 5800X или Intel i7-12700K\n"
                    "• Топовый: AMD Ryzen 7 7800X3D или Intel i9-13900K\n\n"
                    "Какой бюджет вы рассматриваете?",
                    False
                )
            return (
                "💻 Выбор процессора зависит от задач:\n\n"
                "• Офис: Intel i5 или AMD Ryzen 5\n"
                "• Игры: Intel i7 или AMD Ryzen 7\n"
                "• Видео: Intel i9 или AMD Ryzen 9\n\n"
                "Для чего вам компьютер?",
                False
            )

        # === РЕМОНТ МАТЕРИНСКОЙ ПЛАТЫ ===
        if 'ремонт' in text and ('мп' in text or 'материн' in text or 'плат' in text):
            session['services'] = ['motherboard_repair']
            session['awaiting_confirmation'] = True
            return (
                "🔧 Ремонт материнской платы - от 3000 руб.\n\n"
                "В стоимость входит:\n"
                "• Диагностика материнской платы\n"
                "• Замена вышедших из строя компонентов\n"
                "• Пайка и восстановление\n\n"
                "Гарантия на работу - 12 месяцев.\n\n"
                "Хотите записаться?",
                True
            )

        # === ПРОБЛЕМА ===
        if 'проблем' in text:
            return ("Расскажите подробнее, что случилось с компьютером?", False)

        # === ЧИСТКА ===
        if 'чистк' in text or 'пыл' in text or 'почист' in text:
            session['services'] = ['cleaning']
            session['awaiting_confirmation'] = True
            return (
                "🧹 Чистка компьютера от пыли - 500 руб.\n\n"
                "В стоимость входит:\n"
                "• Полная разборка системного блока\n"
                "• Чистка всех компонентов\n"
                "• Проверка вентиляторов\n\n"
                "Хотите записаться?",
                True
            )

        # === ПЕРЕГРЕВ ===
        if 'перегрев' in text or 'греет' in text:
            session['services'] = ['cleaning']
            session['awaiting_confirmation'] = True
            return (
                "🔍 Похоже на перегрев!\n\n"
                "Причины:\n"
                "• Забит пылью системный блок\n"
                "• Высохла термопаста\n"
                "• Не работает кулер\n\n"
                "✅ Чистка от пыли - 500 руб.\n"
                "Замена термопасты - 700 руб.\n\n"
                "Хотите записаться на чистку?",
                True
            )

        # === ТОРМОЗИТ ===
        if 'тормоз' in text or 'завис' in text or 'медлен' in text:
            session['services'] = ['diagnostics']
            session['awaiting_confirmation'] = True
            return (
                "🐌 Компьютер тормозит?\n\n"
                "Нужна диагностика - 500 руб.\n"
                "Хотите записаться?",
                True
            )

        # === НЕ ВКЛЮЧАЕТСЯ ===
        if 'не включа' in text or 'не загружа' in text:
            session['services'] = ['diagnostics']
            session['awaiting_confirmation'] = True
            return (
                "🖥 Проблемы с включением.\n\n"
                "Рекомендую диагностику - 500 руб.\n"
                "Хотите записаться?",
                True
            )

        # === ШУМ ===
        if 'шум' in text or 'гудит' in text:
            session['services'] = ['cleaning']
            session['awaiting_confirmation'] = True
            return (
                "🔊 Шумный компьютер?\n\n"
                "Нужна чистка - 500 руб.\n"
                "Хотите записаться?",
                True
            )

        # === УСТАНОВКА WINDOWS ===
        if 'виндовс' in text or 'windows' in text or 'установк' in text:
            session['services'] = ['os_install']
            session['awaiting_confirmation'] = True
            return (
                "🖥 Установка Windows - от 1000 руб.\n\n"
                "В стоимость входит:\n"
                "• Установка системы\n"
                "• Установка драйверов\n"
                "• Базовое ПО\n\n"
                "Хотите записаться?",
                True
            )

        # === ПОМОЩЬ ===
        if 'помощ' in text or 'помоги' in text:
            return ("Расскажите, что случилось с компьютером?", False)

        # === ВИДЕОКАРТА ===
        if 'видеокарт' in text:
            return (
                "🎮 По поводу видеокарты:\n\n"
                "• Для игр: RTX 4060 / RX 7600\n"
                "• Для игр и работы: RTX 4070 / RX 7800\n"
                "• Для профессиональной работы: RTX 4080 / RX 7900\n\n"
                "Какие задачи вы решаете?",
                False
            )

        # === ОБЩИЙ ВОПРОС О КОМПЬЮТЕРЕ ===
        if 'компьютер' in text or 'ноутбук' in text:
            return (random.choice([
                'Интересно! У вас какой компьютер - ноутбук или стационарный?',
                'А вы знаете, что профилактика продлевает жизнь компьютеру?'
            ]), False)

        return (None, False)

    def get_dialog_response(self, text, session):
        """Естественный диалог"""

        # === ПРИВЕТСТВИЕ ===
        if any(word in text for word in ['привет', 'здравствуй', 'здравствуйте', 'хай', 'добрый день']):
            return random.choice([
                'Привет! Как у вас дела?',
                'Здравствуйте! Рад вас видеть! Как жизнь?'
            ])

        # === КАК ДЕЛА ===
        if any(word in text for word in ['как дела', 'как жизнь', 'как настроение']):
            return random.choice([
                'У меня всё отлично! Общаюсь с вами и помогаю с компьютерами. А у вас?',
                'Прекрасно! Что нового у вас?'
            ])

        # === "Я УЖЕ ОТВЕТИЛ" ===
        if 'уже ответил' in text or 'уже сказал' in text:
            return random.choice([
                'Прошу прощения, не заметил! 😊\n'
                'Тогда просто расскажите, что вас интересует.',
                'Извините, я немного рассеянный! 😄\n'
                'Что бы вы хотели обсудить?'
            ])

        # === "НЕ ХОЧУ" ===
        if any(word in text for word in ['не хочу', 'не буду', 'не интересно']):
            return random.choice([
                'Понял! Может, обсудим что-то другое?',
                'Хорошо! Если передумаете - я здесь.'
            ])

        # === ХОРОШО ===
        if any(word in text for word in ['хорошо', 'отлично', 'прекрасно', 'супер', 'нормально']):
            if session['message_count'] <= 2:
                return random.choice([
                    'Рад это слышать! Чем вы увлекаетесь?',
                    'Отлично! Расскажите, чем занимаетесь в жизни?'
                ])
            else:
                return random.choice([
                    'Отлично! Что вас интересует?',
                    'Здорово! Может, есть вопросы по компьютеру?'
                ])

        # === НЕТ ===
        if text in ['нет', 'не', 'неа', 'никак']:
            if session.get('has_ordered'):
                return 'Понял! Если будут ещё вопросы - я здесь.'
            return random.choice([
                'Понял! Если что-то понадобится - я здесь.',
                'Хорошо! Буду ждать ваших вопросов.'
            ])

        # === ДА ===
        if text in ['да', 'ага', 'угу', 'конечно', 'ок']:
            if session.get('has_ordered'):
                return 'Отлично! Если будут ещё вопросы - я здесь.'
            return random.choice([
                'Понял! Что ещё хотите обсудить?',
                'Хорошо! Если нужна помощь - я здесь.'
            ])

        # === ВОПРОС ===
        if '?' in text:
            return random.choice([
                'Хороший вопрос! Что именно вас интересует?',
                'Давайте обсудим! Расскажите подробнее.'
            ])

        # === "ЧТО РАССКАЗАТЬ" ===
        if any(word in text for word in ['что рассказать', 'что делать', 'что сказать']):
            return random.choice([
                'Расскажите о своих увлечениях или хобби.',
                'Можете рассказать, чем вы занимаетесь в жизни.',
                'Расскажите, какой у вас компьютер.'
            ])

        # === ОБУЧЕНИЕ ===
        if any(word in text for word in ['учусь', 'учёба', 'студент', 'курсовая']):
            return random.choice([
                'Учёба - это важно! А вы используете компьютер для учёбы?',
                'Студент? Отлично! Компьютер - главный помощник в учёбе!'
            ])

        # === ЕСЛИ УЖЕ ЗАКАЗАЛ ===
        if session.get('has_ordered'):
            return random.choice([
                'Если нужна ещё помощь - просто скажите!',
                'Что ещё вас интересует?'
            ])

        # === "СЛОЖНО СКАЗАТЬ" ===
        if 'сложно' in text:
            return random.choice([
                'Понимаю! Может, тогда расскажете, что вам интересно?',
                'Хорошо! Если придумаете - напишите.'
            ])

        # === ОБЩИЙ ОТВЕТ ===
        general_responses = [
            'Интересно! Расскажите ещё что-нибудь.',
            'Понимаю! А как вы обычно проводите свободное время?',
            'Понял! Если у вас есть вопросы по компьютеру - спрашивайте.'
        ]
        return random.choice(general_responses)

    def run(self):
        logger.info("Запуск бота...")
        try:
            self.updater.start_polling()
            self.updater.idle()
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            raise


if __name__ == '__main__':
    TOKEN = "8713797987:AAHKMPiS7xELVL6sLbv0n1-YXamzMI7zkM4"
    bot = SmartBot(TOKEN)
    bot.run()