from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.models import User
from shared.database import db
from bot.keyboards.user_kb import get_main_menu, get_phone_keyboard, get_language_keyboard
from bot.states.states import RegistrationStates
from bot.utils.formatters import get_text

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()

        if not user:
            await message.answer(
                "Добро пожаловать! Выберите язык:\n\nXush kelibsiz! Tilni tanlang:",
                reply_markup=get_language_keyboard()
            )
        else:
            lang = user.language
            await message.answer(
                get_text('welcome', lang),
                reply_markup=get_main_menu(lang)
            )
            await state.clear()
    finally:
        session.close()


@router.callback_query(F.data.startswith('lang_'))
async def set_language(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split('_')[1]
    await state.update_data(language=lang)

    session = db.get_session()
    try:
        user = session.query(User).filter_by(telegram_id=callback.from_user.id).first()

        if user:
            user.language = lang
            session.commit()
            await callback.message.edit_text(
                get_text('welcome', lang),
            )
            await callback.message.answer(
                "✅",
                reply_markup=get_main_menu(lang)
            )
        else:
            name_text = "Как вас зовут?" if lang == 'ru' else "Ismingiz nima?"
            await callback.message.edit_text(name_text)
            await state.set_state(RegistrationStates.waiting_for_name)

    finally:
        session.close()

    await callback.answer()


@router.message(RegistrationStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    data = await state.get_data()
    lang = data.get('language', 'ru')

    phone_text = "Отправьте ваш номер телефона:" if lang == 'ru' else "Telefon raqamingizni yuboring:"
    await message.answer(phone_text, reply_markup=get_phone_keyboard(lang))
    await state.set_state(RegistrationStates.waiting_for_phone)


@router.message(RegistrationStates.waiting_for_phone, F.contact)
async def process_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get('language', 'ru')

    session = db.get_session()
    try:
        user = User(
            telegram_id=message.from_user.id,
            name=data['name'],
            phone=message.contact.phone_number,
            language=lang
        )
        session.add(user)
        session.commit()

        success_text = "✅ Регистрация завершена!" if lang == 'ru' else "✅ Ro'yxatdan o'tish tugallandi!"
        await message.answer(success_text, reply_markup=get_main_menu(lang))
        await state.clear()

    except Exception as e:
        await message.answer(f"Ошибка: {str(e)}")
    finally:
        session.close()


@router.message(Command('menu'))
@router.callback_query(F.data == 'main_menu')
async def show_main_menu(event, state: FSMContext):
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

        if isinstance(event, CallbackQuery):
            await event.message.delete()
            await event.answer()

        await message.answer(
            get_text('main_menu', lang),
            reply_markup=get_main_menu(lang)
        )
        await state.clear()

    finally:
        session.close()
