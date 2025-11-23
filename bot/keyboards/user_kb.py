from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.helpers import get_text


def get_main_menu(lang='ru'):
    kb = ReplyKeyboardBuilder()
    kb.button(text=get_text('catalog', lang))
    kb.button(text=get_text('my_cart', lang))
    kb.button(text=get_text('my_orders', lang))
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)


def get_phone_keyboard(lang='ru'):
    text = 'Отправить номер телефона' if lang == 'ru' else 'Telefon raqamini yuborish'
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text, request_contact=True)]],
        resize_keyboard=True
    )


def get_categories_keyboard(categories, lang='ru'):
    kb = InlineKeyboardBuilder()
    for cat in categories:
        name = cat.name_uz if lang == 'uz' and cat.name_uz else cat.name
        kb.button(text=f"{cat.emoji} {name}", callback_data=f"cat_{cat.id}")
    kb.button(text=get_text('back', lang), callback_data="main_menu")
    kb.adjust(2)
    return kb.as_markup()


def get_products_keyboard(products, category_id, lang='ru'):
    kb = InlineKeyboardBuilder()
    for prod in products:
        name = prod.name_uz if lang == 'uz' and prod.name_uz else prod.name
        kb.button(text=name, callback_data=f"prod_{prod.id}")
    kb.button(text=get_text('back', lang), callback_data="catalog")
    kb.adjust(1)
    return kb.as_markup()


def get_product_keyboard(product_id, lang='ru'):
    kb = InlineKeyboardBuilder()
    kb.button(text=get_text('add_to_cart', lang), callback_data=f"add_{product_id}")
    kb.button(text=get_text('back', lang), callback_data="back_to_products")
    kb.adjust(1)
    return kb.as_markup()


def get_quantity_keyboard(product_id, current_qty=1):
    kb = InlineKeyboardBuilder()
    kb.button(text="➖", callback_data=f"qty_dec_{product_id}")
    kb.button(text=f"{current_qty}", callback_data="qty_current")
    kb.button(text="➕", callback_data=f"qty_inc_{product_id}")
    kb.button(text="✅ Подтвердить", callback_data=f"qty_confirm_{product_id}_{current_qty}")
    kb.adjust(3, 1)
    return kb.as_markup()


def get_cart_keyboard(lang='ru'):
    kb = InlineKeyboardBuilder()
    kb.button(text=get_text('checkout', lang), callback_data="checkout")
    kb.button(text=get_text('clear_cart', lang), callback_data="clear_cart")
    kb.button(text=get_text('back', lang), callback_data="main_menu")
    kb.adjust(1)
    return kb.as_markup()


def get_payment_keyboard(lang='ru'):
    kb = InlineKeyboardBuilder()
    cash_text = 'Наличные курьеру' if lang == 'ru' else 'Kuryerga naqd pul'
    card_text = 'Карта курьеру' if lang == 'ru' else 'Kuryerga karta'

    kb.button(text=f"💵 {cash_text}", callback_data="pay_cash")
    kb.button(text=f"💳 {card_text}", callback_data="pay_card")
    kb.button(text=get_text('back', lang), callback_data="cancel_order")
    kb.adjust(1)
    return kb.as_markup()


def get_language_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="🇷🇺 Русский", callback_data="lang_ru")
    kb.button(text="🇺🇿 O'zbek", callback_data="lang_uz")
    kb.adjust(2)
    return kb.as_markup()
