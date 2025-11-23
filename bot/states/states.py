from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()


class ShoppingStates(StatesGroup):
    browsing_categories = State()
    browsing_products = State()
    viewing_product = State()
    choosing_quantity = State()


class OrderStates(StatesGroup):
    waiting_for_address = State()
    waiting_for_date = State()
    waiting_for_time = State()
    choosing_payment = State()
    confirming = State()


class AdminStates(StatesGroup):
    choosing_action = State()
    adding_category = State()
    adding_product_name = State()
    adding_product_price = State()
    adding_product_category = State()
    adding_product_photo = State()
    editing_product = State()
    deleting_product = State()
