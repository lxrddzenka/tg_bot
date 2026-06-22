# sales_manager.py
import random
from datetime import datetime


class SalesManager:
    def __init__(self):
        self.services = {
            'diagnostics': {
                'name': 'Диагностика компьютера',
                'price': '500 руб.',
                'description': 'Полная диагностика всех компонентов ПК'
            },
            'hdd_replacement': {
                'name': 'Замена жёсткого диска',
                'price': 'от 1500 руб.',
                'description': 'Замена HDD/SSD с переносом данных'
            },
            'os_install': {
                'name': 'Установка ОС',
                'price': 'от 1000 руб.',
                'description': 'Установка Windows/Linux с драйверами'
            },
            'power_supply': {
                'name': 'Замена блока питания',
                'price': '800 руб.',
                'description': 'Замена блока питания компьютера'
            },
            'cleaning': {
                'name': 'Чистка от пыли',
                'price': '500 руб.',
                'description': 'Профессиональная чистка от пыли'
            },
            'thermal_paste': {
                'name': 'Замена термопасты',
                'price': '700 руб.',
                'description': 'Замена термопасты на процессоре'
            },
            'ram_upgrade': {
                'name': 'Замена ОЗУ',
                'price': 'от 1000 руб.',
                'description': 'Замена/добавление оперативной памяти'
            },
            'motherboard_repair': {
                'name': 'Ремонт материнской платы',
                'price': 'от 3000 руб.',
                'description': 'Ремонт материнской платы'
            },
            'gpu_diagnostics': {
                'name': 'Диагностика видеокарты',
                'price': '500 руб.',
                'description': 'Диагностика видеокарты'
            }
        }

        self.promotions = [
            {
                'name': 'Комплексный ремонт',
                'description': 'Диагностика + замена диска + установка ОС = 3000 руб.',
                'saving': '1000 руб.'
            },
            {
                'name': 'Быстрый старт',
                'description': 'Диагностика + установка ОС = 1500 руб.',
                'saving': '200 руб.'
            },
            {
                'name': 'Апгрейд ПК',
                'description': 'Замена диска + замена ОЗУ + чистка = 2000 руб.',
                'saving': '500 руб.'
            }
        ]

    def get_service_info(self, service_key):
        """Получение информации об услуге"""
        return self.services.get(service_key, None)

    def generate_offer(self, service_history):
        """Генерация коммерческого предложения на основе истории"""
        if not service_history:
            return self.get_default_offer()

        if len(service_history) == 1:
            return self.get_single_service_offer(service_history[0])

        if len(service_history) >= 2:
            return self.get_complex_offer(service_history)

        return self.get_default_offer()

    def get_default_offer(self):
        """Стандартное предложение"""
        offers = [
            '💻 Хотите вернуть свой компьютер к жизни?\n\n'
            'Диагностика + ремонт = идеальное решение!\n'
            'Специальное предложение: диагностика + замена диска = 2000 руб.\n'
            'Напишите "Да", чтобы узнать подробности.',

            '🖥 Проблемы с компьютером?\n\n'
            'Мы решим их быстро и качественно!\n'
            'Диагностика - 500 руб. При заказе ремонта - диагностика бесплатно!\n'
            'Интересует?',

            '🔧 Ваш компьютер заслуживает лучшего!\n\n'
            'Профессиональный ремонт с гарантией.\n'
            'Выезд мастера - бесплатно!\n'
            'Что именно вас беспокоит?'
        ]
        return random.choice(offers)

    def get_single_service_offer(self, service_key):
        """Предложение на основе одной услуги"""
        service = self.services.get(service_key)
        if not service:
            return self.get_default_offer()

        offers = [
            f'🔹 Вы выбрали {service["name"]}.\n\n'
            f'Стоимость: {service["price"]}\n'
            f'{service["description"]}\n\n'
            'Хотите записаться? У нас есть комплексные предложения со скидкой!',

            f'Отличный выбор! {service["name"]} - это ключ к решению проблемы.\n\n'
            f'Стоимость: {service["price"]}\n\n'
            'А если добавить другие услуги, получите скидку до 15%!'
        ]
        return random.choice(offers)

    def get_complex_offer(self, service_history):
        """Комплексное предложение на основе нескольких услуг"""
        services_names = [self.services.get(s, {}).get('name', s) for s in service_history[:3]]
        services_str = ', '.join(services_names)

        offer = f'🌟 Комплексное обслуживание!\n\n'
        offer += f'Вы заинтересованы в: {services_str}\n\n'
        offer += '🔥 Специальное предложение:\n'
        offer += 'Диагностика + замена диска + установка ОС = 3000 руб.\n'
        offer += 'Экономия: 1000 руб. по сравнению с отдельными услугами!\n\n'
        offer += 'Также даём расширенную гарантию 1 год на все работы.\n'
        offer += 'Устраивает такая цена?'

        return offer

    def generate_promo(self, intent):
        """Генерация промо-сообщения"""
        promo_map = {
            'diagnostics': 'При заказе ремонта - диагностика бесплатно!',
            'hdd_replacement': 'При замене диска - перенос данных в подарок!',
            'os_install': 'При установке ОС - установка драйверов в подарок!'
        }

        base_promo = random.choice(self.promotions)

        if intent in promo_map:
            return f'{promo_map[intent]}\n\n🔥 {base_promo["name"]}: {base_promo["description"]}'

        return f'🔥 {base_promo["name"]}: {base_promo["description"]}'