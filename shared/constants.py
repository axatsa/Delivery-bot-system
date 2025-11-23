import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_IDS = [int(x.strip()) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///delivery.db')

DELIVERY_PRICE = float(os.getenv('DELIVERY_PRICE', 15000))
MIN_ORDER_AMOUNT = float(os.getenv('MIN_ORDER_AMOUNT', 50000))
WORKING_HOURS_START = os.getenv('WORKING_HOURS_START', '09:00')
WORKING_HOURS_END = os.getenv('WORKING_HOURS_END', '23:00')

ENABLE_MULTILANG = os.getenv('ENABLE_MULTILANG', 'True').lower() == 'true'
DEFAULT_LANG = os.getenv('DEFAULT_LANG', 'ru')

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-change-this-in-production')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
ALLOWED_HOSTS = [x.strip() for x in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')]

PAYMENT_TYPES = {
    'cash': {'ru': 'Наличные курьеру', 'uz': 'Kuryerga naqd pul'},
    'card_on_delivery': {'ru': 'Карта курьеру', 'uz': 'Kuryerga karta'}
}

ORDER_STATUSES = {
    'new': {'ru': 'Новый', 'uz': 'Yangi'},
    'confirmed': {'ru': 'Подтвержден', 'uz': 'Tasdiqlangan'},
    'preparing': {'ru': 'Готовится', 'uz': 'Tayyorlanmoqda'},
    'delivering': {'ru': 'Доставляется', 'uz': 'Yetkazilmoqda'},
    'completed': {'ru': 'Выполнен', 'uz': 'Bajarildi'},
    'cancelled': {'ru': 'Отменен', 'uz': 'Bekor qilindi'}
}
