# main.py
import logging
import sys
from bot_no_proxy import TelegramBot

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

def main():
    TOKEN = "8713797987:AAHKMPiS7xELVL6sLbv0n1-YXamzMI7zkM4"

    try:
        bot = TelegramBot(TOKEN)
        print("✅ Бот запущен! Нажмите Ctrl+C для остановки.")
        bot.run()
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        logging.error(f"Critical error: {e}")

if __name__ == '__main__':
    main()