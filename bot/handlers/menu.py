from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.models import User, Category, Product
from shared.database import db
from bot.keyboards.user_kb import get_categories_keyboard, get_products_keyboard, get_product_keyboard, get_quantity_keyboard
from bot.utils.formatters import get_text, format_product

router = Router()


@router.message(F.text.in_(['📖 Каталог', '📖 Katalog']))
@router.callback_query(F.data == 'catalog')
async def show_catalog(event, state: FSMContext):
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

        categories = session.query(Category).order_by(Category.sort_order).all()

        if not categories:
            await message.answer("Каталог пуст" if lang == 'ru' else "Katalog bo'sh")
            return

        text = get_text('choose_category', lang)

        if isinstance(event, CallbackQuery):
            await event.message.edit_text(text, reply_markup=get_categories_keyboard(categories, lang))
            await event.answer()
        else:
            await message.answer(text, reply_markup=get_categories_keyboard(categories, lang))

    finally:
        session.close()


@router.callback_query(F.data.startswith('cat_'))
async def show_category_products(callback: CallbackQuery, state: FSMContext):
    category_id = int(callback.data.split('_')[1])
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=callback.from_user.id).first()
        lang = user.language if user else 'ru'

        category = session.query(Category).filter_by(id=category_id).first()
        products = session.query(Product).filter_by(
            category_id=category_id,
            is_available=True
        ).order_by(Product.sort_order).all()

        if not products:
            await callback.answer("В этой категории пока нет товаров")
            return

        cat_name = category.name_uz if lang == 'uz' and category.name_uz else category.name
        text = f"{category.emoji} {cat_name}\n\n{get_text('choose_product', lang)}"

        await state.update_data(current_category=category_id)
        await callback.message.edit_text(
            text,
            reply_markup=get_products_keyboard(products, category_id, lang)
        )

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data.startswith('prod_'))
async def show_product(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split('_')[1])
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=callback.from_user.id).first()
        lang = user.language if user else 'ru'

        product = session.query(Product).filter_by(id=product_id).first()

        if not product:
            await callback.answer("Товар не найден")
            return

        text = format_product(product, lang)

        if product.photo_url:
            await callback.message.delete()
            await callback.message.answer_photo(
                photo=product.photo_url,
                caption=text,
                reply_markup=get_product_keyboard(product_id, lang)
            )
        else:
            await callback.message.edit_text(
                text,
                reply_markup=get_product_keyboard(product_id, lang)
            )

        await state.update_data(current_product=product_id)

    finally:
        session.close()

    await callback.answer()


@router.callback_query(F.data.startswith('add_'))
async def add_to_cart_quantity(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split('_')[1])

    quantity_text = "Выберите количество:" if True else "Miqdorni tanlang:"
    await callback.message.answer(
        quantity_text,
        reply_markup=get_quantity_keyboard(product_id, 1)
    )
    await callback.answer()


@router.callback_query(F.data.startswith('qty_inc_'))
async def increase_quantity(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split('_')[2])
    current_text = callback.message.reply_markup.inline_keyboard[0][1].text
    current_qty = int(current_text)
    new_qty = current_qty + 1

    await callback.message.edit_reply_markup(
        reply_markup=get_quantity_keyboard(product_id, new_qty)
    )
    await callback.answer()


@router.callback_query(F.data.startswith('qty_dec_'))
async def decrease_quantity(callback: CallbackQuery, state: FSMContext):
    product_id = int(callback.data.split('_')[2])
    current_text = callback.message.reply_markup.inline_keyboard[0][1].text
    current_qty = int(current_text)

    if current_qty > 1:
        new_qty = current_qty - 1
        await callback.message.edit_reply_markup(
            reply_markup=get_quantity_keyboard(product_id, new_qty)
        )

    await callback.answer()


@router.callback_query(F.data.startswith('qty_confirm_'))
async def confirm_quantity(callback: CallbackQuery, state: FSMContext):
    from bot.handlers.cart import add_to_cart

    parts = callback.data.split('_')
    product_id = int(parts[2])
    quantity = int(parts[3])

    # Добавляем товар в корзину
    add_to_cart(callback.from_user.id, product_id, quantity)

    await callback.message.edit_text(f"✅ Товар добавлен в корзину (x{quantity})")
    await callback.answer()


@router.callback_query(F.data == 'back_to_products')
async def back_to_products(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    category_id = data.get('current_category')

    if category_id:
        await show_category_products(
            CallbackQuery(
                id=callback.id,
                from_user=callback.from_user,
                message=callback.message,
                chat_instance=callback.chat_instance,
                data=f"cat_{category_id}"
            ),
            state
        )
    else:
        await show_catalog(callback, state)
