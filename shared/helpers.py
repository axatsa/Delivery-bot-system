from .models import User, Product, Category, Order, OrderItem
from .constants import PAYMENT_TYPES, ORDER_STATUSES


def get_text(key: str, lang: str = 'ru'):
    translations = {
        'ru': {
            'welcome': 'Добро пожаловать в наш сервис доставки!',
            'choose_category': 'Выберите категорию:',
            'choose_product': 'Выберите товар:',
            'cart_empty': 'Ваша корзина пуста',
            'cart_title': '🛒 Ваша корзина:\n\n',
            'total': 'Итого',
            'delivery': 'Доставка',
            'grand_total': 'К оплате',
            'enter_address': 'Введите адрес доставки:',
            'enter_delivery_date': 'Введите дату доставки (ГГГГ-ММ-ДД):',
            'enter_delivery_time': 'Введите время доставки (ЧЧ:ММ):',
            'choose_payment': 'Выберите способ оплаты:',
            'order_created': '✅ Заказ успешно создан!\n\nНомер заказа: #{order_id}\nСумма: {total} сум',
            'min_order_error': '⚠️ Минимальная сумма заказа: {min_amount} сум',
            'order_history': 'История заказов',
            'no_orders': 'У вас пока нет заказов',
            'back': '◀️ Назад',
            'main_menu': '🏠 Главное меню',
            'catalog': '📖 Каталог',
            'my_cart': '🛒 Корзина',
            'my_orders': '📦 Мои заказы',
            'settings': '⚙️ Настройки',
            'language': '🌐 Язык',
            'add_to_cart': '➕ В корзину',
            'clear_cart': '🗑 Очистить корзину',
            'checkout': '✅ Оформить заказ',
            'sum': 'сум',
        },
        'uz': {
            'welcome': 'Yetkazib berish xizmatimizga xush kelibsiz!',
            'choose_category': 'Kategoriyani tanlang:',
            'choose_product': 'Mahsulotni tanlang:',
            'cart_empty': 'Sizning savatingiz bo\'sh',
            'cart_title': '🛒 Sizning savatingiz:\n\n',
            'total': 'Jami',
            'delivery': 'Yetkazib berish',
            'grand_total': 'To\'lash',
            'enter_address': 'Yetkazib berish manzilini kiriting:',
            'enter_delivery_date': 'Yetkazib berish sanasini kiriting (YYYY-MM-DD):',
            'enter_delivery_time': 'Yetkazib berish vaqtini kiriting (HH:MM):',
            'choose_payment': 'To\'lov usulini tanlang:',
            'order_created': '✅ Buyurtma muvaffaqiyatli yaratildi!\n\nBuyurtma raqami: #{order_id}\nSumma: {total} so\'m',
            'min_order_error': '⚠️ Minimal buyurtma summasi: {min_amount} so\'m',
            'order_history': 'Buyurtmalar tarixi',
            'no_orders': 'Sizda hali buyurtmalar yo\'q',
            'back': '◀️ Orqaga',
            'main_menu': '🏠 Asosiy menyu',
            'catalog': '📖 Katalog',
            'my_cart': '🛒 Savat',
            'my_orders': '📦 Mening buyurtmalarim',
            'settings': '⚙️ Sozlamalar',
            'language': '🌐 Til',
            'add_to_cart': '➕ Savatga',
            'clear_cart': '🗑 Savatni tozalash',
            'checkout': '✅ Buyurtma berish',
            'sum': 'so\'m',
        }
    }
    return translations.get(lang, translations['ru']).get(key, key)


def format_price(price: float, lang: str = 'ru') -> str:
    currency = 'сум' if lang == 'ru' else 'so\'m'
    return f"{price:,.0f} {currency}".replace(',', ' ')


def format_order(order: Order, lang: str = 'ru') -> str:
    text = f"📦 Заказ #{order.id}\n"
    text += f"Статус: {ORDER_STATUSES[order.status.value][lang]}\n"
    text += f"Дата создания: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"

    for item in order.items:
        text += f"• {item.product_name} x{item.quantity} = {format_price(item.subtotal, lang)}\n"

    text += f"\n{get_text('total', lang)}: {format_price(order.total_amount, lang)}\n"
    text += f"{get_text('delivery', lang)}: {format_price(order.delivery_price, lang)}\n"
    text += f"\n{get_text('grand_total', lang)}: {format_price(order.total_amount + order.delivery_price, lang)}\n"

    return text


def format_product(product: Product, lang: str = 'ru') -> str:
    name = product.name_uz if lang == 'uz' and product.name_uz else product.name
    desc = product.description_uz if lang == 'uz' and product.description_uz else product.description

    text = f"📦 {name}\n\n"
    if desc:
        text += f"{desc}\n\n"
    text += f"💰 {format_price(product.price, lang)}"

    return text
