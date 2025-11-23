from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.models import Product, Category, Order, OrderStatus
from shared.database import db
from bot.keyboards.admin_kb import get_admin_menu, get_product_list_keyboard, get_order_status_keyboard, get_categories_admin_keyboard
from bot.states.states import AdminStates
from bot.config import ADMIN_IDS
from bot.utils.notifications import notify_order_status_change

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command('admin'))
async def admin_panel(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет доступа к админ-панели")
        return

    await message.answer("🔧 Админ-панель", reply_markup=get_admin_menu())


@router.callback_query(F.data == 'admin_menu')
async def show_admin_menu(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    await callback.message.edit_text("🔧 Админ-панель", reply_markup=get_admin_menu())
    await callback.answer()


@router.callback_query(F.data == 'admin_stats')
async def show_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    session = db.get_session()
    try:
        total_orders = session.query(Order).count()
        new_orders = session.query(Order).filter_by(status=OrderStatus.NEW).count()
        completed_orders = session.query(Order).filter_by(status=OrderStatus.COMPLETED).count()
        total_products = session.query(Product).count()

        # Подсчитываем общую выручку из завершенных заказов
        from sqlalchemy import func
        total_revenue = session.query(func.sum(Order.total_amount + Order.delivery_price)).filter_by(
            status=OrderStatus.COMPLETED
        ).scalar() or 0

        text = f"📊 Статистика:\n\n"
        text += f"📦 Всего заказов: {total_orders}\n"
        text += f"🆕 Новых заказов: {new_orders}\n"
        text += f"✅ Завершено: {completed_orders}\n"
        text += f"🛍 Товаров: {total_products}\n"
        text += f"💰 Выручка: {total_revenue:,.0f} сум\n"

        await callback.message.edit_text(text, reply_markup=get_admin_menu())

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'admin_orders')
async def show_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    session = db.get_session()
    try:
        orders = session.query(Order).filter(
            Order.status.in_([OrderStatus.NEW, OrderStatus.CONFIRMED, OrderStatus.PREPARING, OrderStatus.DELIVERING])
        ).order_by(Order.created_at.desc()).limit(10).all()

        if not orders:
            await callback.message.edit_text("Нет активных заказов", reply_markup=get_admin_menu())
            await callback.answer()
            return

        for order in orders:
            text = f"📦 Заказ #{order.id}\n"
            text += f"Клиент: {order.user.name} ({order.user.phone})\n"
            text += f"Адрес: {order.delivery_address}\n"
            text += f"Время: {order.delivery_date} {order.delivery_time}\n"
            text += f"Статус: {order.status.value}\n"
            text += f"Сумма: {order.total_amount + order.delivery_price} сум\n\n"

            for item in order.items:
                text += f"• {item.product_name} x{item.quantity}\n"

            await callback.message.answer(text, reply_markup=get_order_status_keyboard(order.id))

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data.startswith('order_'))
async def change_order_status(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    parts = callback.data.split('_')
    action = parts[1]
    order_id = int(parts[2])

    status_map = {
        'confirm': OrderStatus.CONFIRMED,
        'preparing': OrderStatus.PREPARING,
        'delivering': OrderStatus.DELIVERING,
        'completed': OrderStatus.COMPLETED,
        'cancel': OrderStatus.CANCELLED
    }

    new_status = status_map.get(action)

    if not new_status:
        await callback.answer("Неизвестное действие")
        return

    session = db.get_session()
    try:
        order = session.query(Order).filter_by(id=order_id).first()

        if not order:
            await callback.answer("Заказ не найден")
            return

        order.status = new_status
        session.commit()

        await callback.message.edit_text(f"✅ Статус заказа #{order_id} изменен на: {new_status.value}")

        from aiogram import Bot
        bot = Bot(token=os.getenv('BOT_TOKEN'))
        await notify_order_status_change(bot, order.user.telegram_id, order, order.user.language)
        await bot.session.close()

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'admin_add_product')
async def start_add_product(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    await callback.message.edit_text("Введите название товара:")
    await state.set_state(AdminStates.adding_product_name)
    await callback.answer()


@router.message(AdminStates.adding_product_name)
async def process_product_name(message: Message, state: FSMContext):
    await state.update_data(product_name=message.text)
    await message.answer("Введите цену товара:")
    await state.set_state(AdminStates.adding_product_price)


@router.message(AdminStates.adding_product_price)
async def process_product_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
        await state.update_data(product_price=price)

        session = db.get_session()
        try:
            categories = session.query(Category).all()
            await message.answer(
                "Выберите категорию:",
                reply_markup=get_categories_admin_keyboard(categories)
            )
            await state.set_state(AdminStates.adding_product_category)
        finally:
            session.close()

    except ValueError:
        await message.answer("Неверный формат цены. Попробуйте снова:")


@router.callback_query(F.data.startswith('admin_cat_'))
async def process_product_category(callback: CallbackQuery, state: FSMContext):
    category_id = int(callback.data.split('_')[2])
    data = await state.get_data()

    session = db.get_session()
    try:
        product = Product(
            name=data['product_name'],
            price=data['product_price'],
            category_id=category_id,
            is_available=True
        )
        session.add(product)
        session.commit()

        await callback.message.edit_text(f"✅ Товар '{product.name}' успешно добавлен!")
        await state.clear()

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'admin_edit_product')
async def start_edit_product(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    session = db.get_session()
    try:
        products = session.query(Product).all()
        if not products:
            await callback.message.edit_text("Нет товаров для редактирования", reply_markup=get_admin_menu())
            await callback.answer()
            return

        await callback.message.edit_text(
            "Выберите товар для редактирования:",
            reply_markup=get_product_list_keyboard(products, 'edit')
        )
    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'admin_delete_product')
async def start_delete_product(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    session = db.get_session()
    try:
        products = session.query(Product).all()
        if not products:
            await callback.message.edit_text("Нет товаров для удаления", reply_markup=get_admin_menu())
            await callback.answer()
            return

        await callback.message.edit_text(
            "Выберите товар для удаления:",
            reply_markup=get_product_list_keyboard(products, 'delete')
        )
    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data.startswith('admin_delete_prod_'))
async def confirm_delete_product(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа")
        return

    product_id = int(callback.data.split('_')[3])

    session = db.get_session()
    try:
        product = session.query(Product).filter_by(id=product_id).first()
        if product:
            product_name = product.name
            session.delete(product)
            session.commit()
            await callback.message.edit_text(f"✅ Товар '{product_name}' удален!")
        else:
            await callback.message.edit_text("Товар не найден")
    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data == 'admin_exit')
async def exit_admin(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("👋 Вы вышли из админ-панели")
    await state.clear()
    await callback.answer()
