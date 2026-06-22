# telegram_bot.py
import logging
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackContext,
    CallbackQueryHandler,
    filters
)

from config import BOT_CONFIG
from nlp_processor import NLPProcessor
from intent_classifier import IntentClassifier
from dialog_manager import DialogManager
from sales_manager import SalesManager

logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, token):
        self.token = token
        self.nlp = NLPProcessor()
        self.classifier = IntentClassifier()
        self.dialog_manager = DialogManager()
        self.sales_manager = SalesManager()
        self.user_sessions = {}

        # Простое создание приложения без дополнительных настроек
        self.application = Application.builder().token(token).build()

        self.setup_handlers()

    def setup_handlers(self):
        """Настройка обработчиков"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("services", self.services_command))
        self.application.add_handler(CommandHandler("prices", self.prices_command))
        self.application.add_handler(CommandHandler("contacts", self.contacts_command))
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice))

        logger.info("Обработчики настроены")

    def get_session(self, user_id):
        """Получение сессии пользователя"""
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'history': [],
                'services': [],
                'theme': None,
                'last_interaction': datetime.now()
            }
        return self.user_sessions[user_id]

    async def start(self, update: Update, context: CallbackContext):
        """Обработчик команды /start"""
        user_id = update.effective_user.id
        session = self.get_session(user_id)

        keyboard = [
            [InlineKeyboardButton("📋 Услуги", callback_data='services')],
            [InlineKeyboardButton("💰 Цены", callback_data='prices')],
            [InlineKeyboardButton("📞 Контакты", callback_data='contacts')],
            [InlineKeyboardButton("❓ Помощь", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        welcome_text = (
            "👋 Привет! Я PC-Доктор - ваш помощник по ремонту компьютеров.\n\n"
            "Я помогу вам:\n"
            "• Диагностировать проблемы с ПК\n"
            "• Заменить комплектующие\n"
            "• Установить операционную систему\n"
            "• И многое другое!\n\n"
            "Что вас интересует?"
        )

        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
        session['last_interaction'] = datetime.now()

    async def help_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /help"""
        help_text = (
            "🤖 Я - чат-бот по ремонту компьютеров.\n\n"
            "Вот что я умею:\n"
            "🔹 Отвечать на вопросы о ремонте ПК\n"
            "🔹 Консультировать по услугам\n"
            "🔹 Записывать на ремонт\n"
            "🔹 Давать скидки и спецпредложения\n\n"
            "Просто напишите мне, что вас интересует!\n\n"
            "Доступные команды:\n"
            "/start - начать заново\n"
            "/services - список услуг\n"
            "/prices - цены\n"
            "/contacts - контакты\n"
            "/help - эта справка"
        )
        await update.message.reply_text(help_text)

    async def services_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /services"""
        text = (
            "📋 Наши услуги:\n\n"
            "1️⃣ Диагностика компьютера - 500 руб.\n"
            "   🔹 Выявление всех неисправностей\n"
            "   🔹 Заключение и рекомендации\n\n"
            "2️⃣ Замена жёсткого диска - от 1500 руб.\n"
            "   🔹 Установка HDD/SSD\n"
            "   🔹 Перенос данных\n\n"
            "3️⃣ Установка ОС - от 1000 руб.\n"
            "   🔹 Windows 10/11 или Linux\n"
            "   🔹 Установка драйверов\n\n"
            "4️⃣ Замена блока питания - 800 руб.\n"
            "5️⃣ Чистка от пыли - 500 руб.\n"
            "6️⃣ Замена термопасты - 700 руб.\n"
            "7️⃣ Ремонт материнской платы - от 3000 руб.\n\n"
            "Напишите, что именно вас интересует!"
        )

        keyboard = [
            [InlineKeyboardButton("🔧 Диагностика", callback_data='service_diagnostics')],
            [InlineKeyboardButton("💾 Замена диска", callback_data='service_hdd_replacement')],
            [InlineKeyboardButton("🖥 Установка ОС", callback_data='service_os_install')],
            [InlineKeyboardButton("💰 Все цены", callback_data='prices')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(text, reply_markup=reply_markup)

    async def prices_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /prices"""
        text = (
            "💰 Наши цены:\n\n"
            "┌─────────────────────────────────┐\n"
            "│ Диагностика ПК         500 руб. │\n"
            "│ Замена HDD/SSD       от 1500 руб.│\n"
            "│ Установка ОС          от 1000 руб.│\n"
            "│ Замена блока питания   800 руб. │\n"
            "│ Чистка от пыли         500 руб. │\n"
            "│ Замена термопасты      700 руб. │\n"
            "│ Ремонт МП              от 3000 руб.│\n"
            "└─────────────────────────────────┘\n\n"
            "🔥 При заказе 2 услуг - скидка 10%!\n"
            "🔥 При заказе 3 услуг - скидка 15%!\n"
            "🔥 Для студентов - доп. скидка 10%!"
        )
        await update.message.reply_text(text)

    async def contacts_command(self, update: Update, context: CallbackContext):
        """Обработчик команды /contacts"""
        text = (
            "📞 Наши контакты:\n\n"
            "📍 Адрес: г. Москва, ул. Компьютерная, д. 1\n"
            "📱 Телефон: +7 (999) 123-45-67\n"
            "✉️ Email: service@pcrepair.ru\n"
            "🕒 Режим работы: Пн-Вс 9:00-21:00\n\n"
            "Выезд мастера по городу - бесплатно!"
        )
        await update.message.reply_text(text)

    async def button_callback(self, update: Update, context: CallbackContext):
        """Обработчик нажатий на кнопки"""
        query = update.callback_query
        await query.answer()

        user_id = update.effective_user.id
        session = self.get_session(user_id)
        data = query.data

        if data.startswith('service_'):
            service_key = data.replace('service_', '')
            service = self.sales_manager.get_service_info(service_key)
            if service:
                if service_key not in session['services']:
                    session['services'].append(service_key)

                text = (
                    f"✅ Вы выбрали {service['name']}.\n\n"
                    f"💰 Стоимость: {service['price']}\n"
                    f"📝 {service['description']}\n\n"
                    "Хотите записаться? Напишите 'Да' или 'Записаться'."
                )
                await query.edit_message_text(text)

        elif data == 'services':
            await self.services_command(update, context)
            await query.edit_message_text("📋 Выберите услугу:")

        elif data == 'prices':
            await self.prices_command(update, context)
            await query.edit_message_text("💰 Цены на услуги:")

        elif data == 'contacts':
            await self.contacts_command(update, context)
            await query.edit_message_text("📞 Контакты:")

        elif data == 'help':
            await self.help_command(update, context)
            await query.edit_message_text("❓ Помощь:")

        elif data == 'order':
            if session['services']:
                services_str = ', '.join(session['services'])
                text = (
                    f"📝 Ваш заказ:\n\n"
                    f"Услуги: {services_str}\n\n"
                    f"Скоро с вами свяжется менеджер для подтверждения.\n"
                    f"Ожидайте звонок в течение 15 минут."
                )
                await query.edit_message_text(text)
            else:
                await query.edit_message_text("Вы ещё не выбрали услуги. Нажмите /services")

        session['last_interaction'] = datetime.now()

    async def handle_message(self, update: Update, context: CallbackContext):
        """Обработка текстовых сообщений"""
        user_id = update.effective_user.id
        session = self.get_session(user_id)
        text = update.message.text

        response = self.process_text(text, session)

        keyboard = None
        if any(word in response.lower() for word in ['диагностик', 'замен', 'установк']):
            keyboard = [
                [InlineKeyboardButton("📝 Записаться", callback_data='order')],
                [InlineKeyboardButton("💰 Цены", callback_data='prices')],
                [InlineKeyboardButton("📋 Услуги", callback_data='services')]
            ]

        if keyboard:
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(response, reply_markup=reply_markup)
        else:
            await update.message.reply_text(response)

        session['last_interaction'] = datetime.now()

    def process_text(self, text, session):
        """Обработка текста и генерация ответа"""
        processed = self.nlp.process_input(text)

        if any(word in processed for word in ['да', 'хочу', 'записывайте', 'записаться']):
            if session['services']:
                services_str = ', '.join(session['services'])
                return (
                    f"✅ Отлично! Записываю вас на: {services_str}\n\n"
                    "Скоро с вами свяжется менеджер для уточнения времени.\n"
                    "Ожидайте звонок в течение 15 минут.\n\n"
                    "Если хотите добавить ещё услуги - нажмите /services"
                )

        intent = self.classifier.classify(processed)
        answer = None

        service_info = self.sales_manager.get_service_info(intent) if intent else None
        if service_info:
            if intent not in session['services']:
                session['services'].append(intent)
            answer = service_info['description'] + f"\n\n💰 Стоимость: {service_info['price']}"

        if not answer and intent:
            intent_data = BOT_CONFIG['intents'].get(intent, {})
            if intent_data.get('responses'):
                answer = random.choice(intent_data['responses'])

        if not answer:
            answer = self.dialog_manager.find_answer(processed)

        if not answer:
            answer = self.sales_manager.generate_offer(session['services'])

        if not answer:
            answer = random.choice(BOT_CONFIG['failure_phrases'])

        return answer

    async def handle_voice(self, update: Update, context: CallbackContext):
        """Обработка голосовых сообщений"""
        try:
            from voice_processor import VoiceProcessor

            voice_processor = VoiceProcessor()
            voice = update.message.voice
            file = await context.bot.get_file(voice.file_id)

            text = voice_processor.recognize_from_telegram_voice(file, context.bot)

            if text:
                await update.message.reply_text(f"🎤 Я понял: \"{text}\"")
                user_id = update.effective_user.id
                session = self.get_session(user_id)
                response = self.process_text(text, session)
                await update.message.reply_text(response)
                voice_processor.text_to_speech(response)
            else:
                await update.message.reply_text("Извините, я не разобрал речь. Попробуйте ещё раз.")

        except Exception as e:
            logger.error(f"Voice handling error: {e}")
            await update.message.reply_text("Произошла ошибка при обработке голосового сообщения.")

    def run(self):
        """Запуск бота"""
        logger.info("Запуск Telegram бота...")
        try:
            self.application.run_polling(allowed_updates=Update.ALL_TYPES)
        except Exception as e:
            logger.error(f"Ошибка при запуске: {e}")
            raise


# Для запуска
if __name__ == '__main__':
    TOKEN = "8713797987:AAHKMPiS7xELVL6sLbv0n1-YXamzMI7zkM4"
    bot = TelegramBot(TOKEN)
    bot.run()