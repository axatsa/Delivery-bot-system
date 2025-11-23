from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.models import User, Product
from shared.database import db
from bot.keyboards.user_kb import get_cart_keyboard
from bot.utils.formatters import get_text, format_price
from bot.config import DELIVERY_PRICE, MIN_ORDER_AMOUNT

router = Router()

user_carts = {}


@router.message(F.text.in_(['🛒 Корзина', '🛒 Savat']))
@router.callback_query(F.data == 'view_cart')
async def show_cart(event, state: FSMContext):
    session = db.get_session()
    try:
        if isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            message = event.message
        else:
            user_id = event.from_user.id
            message = event

        user = session.query(User).filter_by(telegram_id=user_id).first()
        lang = user.language if user else 'ru'

        cart = user_carts.get(user_id, {})

        if not cart:
            text = get_text('cart_empty', lang)
            if isinstance(event, CallbackQuery):
                await event.message.edit_text(text)
            else:
                await message.answer(text)
            return

        text = get_text('cart_title', lang)
        total = 0

        for product_id, quantity in cart.items():
            product = session.query(Product).filter_by(id=product_id).first()
            if product:
                subtotal = product.price * quantity
                total += subtotal
                prod_name = product.name_uz if lang == 'uz' and product.name_uz else product.name
                text += f"• {prod_name} x{quantity} = {format_price(subtotal, lang)}\n"

        text += f"\n{get_text('total', lang)}: {format_price(total, lang)}\n"
        text += f"{get_text('delivery', lang)}: {format_price(DELIVERY_PRICE, lang)}\n"
        text += f"\n{get_text('grand_total', lang)}: {format_price(total + DELIVERY_PRICE, lang)}"

        if isinstance(event, CallbackQuery):
            await event.message.edit_text(text, reply_markup=get_cart_keyboard(lang))
            await event.answer()
        else:
            await message.answer(text, reply_markup=get_cart_keyboard(lang))

    finally:
        session.close()


@router.callback_query(F.data == 'clear_cart')
async def clear_cart(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    user_carts[user_id] = {}

    await callback.message.edit_text("🗑 Корзина очищена")
    await callback.answer()


def add_to_cart(user_id: int, product_id: int, quantity: int = 1):
    if user_id not in user_carts:
        user_carts[user_id] = {}

    if product_id in user_carts[user_id]:
        user_carts[user_id][product_id] += quantity
    else:
        user_carts[user_id][product_id] = quantity


def get_cart(user_id: int):
    return user_carts.get(user_id, {})


def clear_user_cart(user_id: int):
    user_carts[user_id] = {}
