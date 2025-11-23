from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_admin_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="➕ Добавить товар", callback_data="admin_add_product")
    kb.button(text="✏️ Редактировать товар", callback_data="admin_edit_product")
    kb.button(text="🗑 Удалить товар", callback_data="admin_delete_product")
    kb.button(text="📊 Статистика", callback_data="admin_stats")
    kb.button(text="📦 Активные заказы", callback_data="admin_orders")
    kb.button(text="◀️ Выход", callback_data="admin_exit")
    kb.adjust(2)
    return kb.as_markup()


def get_product_list_keyboard(products, action='edit'):
    kb = InlineKeyboardBuilder()
    for prod in products:
        kb.button(text=f"{prod.name} - {prod.price} сум", callback_data=f"admin_{action}_prod_{prod.id}")
    kb.button(text="◀️ Назад", callback_data="admin_menu")
    kb.adjust(1)
    return kb.as_markup()


def get_order_status_keyboard(order_id):
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Подтвердить", callback_data=f"order_confirm_{order_id}")
    kb.button(text="🍳 В процессе", callback_data=f"order_preparing_{order_id}")
    kb.button(text="🚚 Доставляется", callback_data=f"order_delivering_{order_id}")
    kb.button(text="✔️ Завершен", callback_data=f"order_completed_{order_id}")
    kb.button(text="❌ Отменить", callback_data=f"order_cancel_{order_id}")
    kb.button(text="◀️ Назад", callback_data="admin_orders")
    kb.adjust(2)
    return kb.as_markup()


def get_categories_admin_keyboard(categories):
    kb = InlineKeyboardBuilder()
    for cat in categories:
        kb.button(text=f"{cat.emoji} {cat.name}", callback_data=f"admin_cat_{cat.id}")
    kb.button(text="◀️ Назад", callback_data="admin_menu")
    kb.adjust(2)
    return kb.as_markup()
