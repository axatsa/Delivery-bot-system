from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.models import User, Product, Order, OrderItem, PaymentType, OrderStatus
from shared.database import db
from bot.keyboards.user_kb import get_payment_keyboard, get_main_menu
from bot.states.states import OrderStates
from bot.utils.formatters import get_text, format_price, format_order
from bot.utils.validators import validate_date, validate_time, is_working_hours, validate_datetime
from bot.utils.notifications import notify_new_order
from bot.config import MIN_ORDER_AMOUNT, DELIVERY_PRICE, WORKING_HOURS_START, WORKING_HOURS_END
from bot.handlers.cart import get_cart, clear_user_cart

router = Router()


@router.callback_query(F.data == 'checkout')
async def start_checkout(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    cart = get_cart(user_id)

    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=user_id).first()
        lang = user.language if user else 'ru'

        if not cart:
            await callback.answer(get_text('cart_empty', lang))
            return

        total = 0
        for product_id, quantity in cart.items():
            product = session.query(Product).filter_by(id=product_id).first()
            if product:
                total += product.price * quantity

        if total < MIN_ORDER_AMOUNT:
            error_msg = get_text('min_order_error', lang).format(min_amount=MIN_ORDER_AMOUNT)
            await callback.answer(error_msg, show_alert=True)
            return

        await state.update_data(cart=cart, total=total)
        await callback.message.edit_text(get_text('enter_address', lang))
        await state.set_state(OrderStates.waiting_for_address)

    finally:
        session.close()

    await callback.answer()


@router.message(OrderStates.waiting_for_address)
async def process_address(message: Message, state: FSMContext):
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()
        lang = user.language if user else 'ru'

        await state.update_data(address=message.text)
        await message.answer(get_text('enter_delivery_date', lang))
        await state.set_state(OrderStates.waiting_for_date)

    finally:
        session.close()


@router.message(OrderStates.waiting_for_date)
async def process_date(message: Message, state: FSMContext):
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()
        lang = user.language if user else 'ru'

        if not validate_date(message.text):
            error_text = "⚠️ Неверная дата. Укажите сегодняшнюю или будущую дату в формате ГГГГ-ММ-ДД (например: 2024-11-25)" if lang == 'ru' else "⚠️ Noto'g'ri sana. Bugungi yoki kelajak sanani YYYY-MM-DD formatida kiriting (masalan: 2024-11-25)"
            await message.answer(error_text)
            return

        await state.update_data(delivery_date=message.text)
        await message.answer(get_text('enter_delivery_time', lang))
        await state.set_state(OrderStates.waiting_for_time)

    finally:
        session.close()


@router.message(OrderStates.waiting_for_time)
async def process_time(message: Message, state: FSMContext):
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()
        lang = user.language if user else 'ru'
        data = await state.get_data()

        if not validate_time(message.text):
            error_text = "Неверный формат времени. Используйте ЧЧ:ММ" if lang == 'ru' else "Noto'g'ri vaqt formati. HH:MM dan foydalaning"
            await message.answer(error_text)
            return

        if not is_working_hours(message.text, WORKING_HOURS_START, WORKING_HOURS_END):
            error_text = f"Мы работаем с {WORKING_HOURS_START} до {WORKING_HOURS_END}" if lang == 'ru' else f"Biz {WORKING_HOURS_START} dan {WORKING_HOURS_END} gacha ishlaymiz"
            await message.answer(error_text)
            return

        # Проверяем что дата и время не в прошлом
        delivery_date = data.get('delivery_date')
        if delivery_date and not validate_datetime(delivery_date, message.text):
            error_text = "⚠️ Время доставки не может быть в прошлом. Укажите будущее время." if lang == 'ru' else "⚠️ Yetkazib berish vaqti o'tmishda bo'lishi mumkin emas. Kelajak vaqtini kiriting."
            await message.answer(error_text)
            return

        await state.update_data(delivery_time=message.text)
        await message.answer(get_text('choose_payment', lang), reply_markup=get_payment_keyboard(lang))
        await state.set_state(OrderStates.choosing_payment)

    finally:
        session.close()


@router.callback_query(F.data.in_(['pay_cash', 'pay_card']))
async def process_payment(callback: CallbackQuery, state: FSMContext):
    payment_type = PaymentType.CASH if callback.data == 'pay_cash' else PaymentType.CARD_ON_DELIVERY
    data = await state.get_data()

    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=callback.from_user.id).first()
        lang = user.language if user else 'ru'

        order = Order(
            user_id=user.id,
            status=OrderStatus.NEW,
            payment_type=payment_type,
            delivery_address=data['address'],
            delivery_date=data['delivery_date'],
            delivery_time=data['delivery_time'],
            total_amount=data['total'],
            delivery_price=DELIVERY_PRICE
        )

        session.add(order)
        session.flush()

        for product_id, quantity in data['cart'].items():
            product = session.query(Product).filter_by(id=product_id).first()
            if product:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    product_price=product.price,
                    quantity=quantity
                )
                session.add(order_item)

        session.commit()

        clear_user_cart(callback.from_user.id)

        success_msg = get_text('order_created', lang).format(
            order_id=order.id,
            total=data['total'] + DELIVERY_PRICE
        )

        await callback.message.edit_text(success_msg)
        menu_text = get_text('main_menu', lang) if lang == 'uz' else "Главное меню"
        await callback.message.answer(menu_text, reply_markup=get_main_menu(lang))

        from aiogram import Bot
        bot = Bot(token=os.getenv('BOT_TOKEN'))
        await notify_new_order(bot, order)
        await bot.session.close()

        await state.clear()

    except Exception as e:
        await callback.message.answer(f"Ошибка при создании заказа: {str(e)}")
    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'cancel_order')
async def cancel_order(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Оформление заказа отменено")
    await callback.answer()


@router.message(F.text.in_(['📦 Мои заказы', '📦 Mening buyurtmalarim']))
async def show_my_orders(message: Message, state: FSMContext):
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()
        lang = user.language if user else 'ru'

        orders = session.query(Order).filter_by(user_id=user.id).order_by(Order.created_at.desc()).limit(10).all()

        if not orders:
            await message.answer(get_text('no_orders', lang))
            return

        for order in orders:
            text = format_order(order, lang)
            await message.answer(text)

    finally:
        session.close()
