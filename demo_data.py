#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для заполнения БД тестовыми данными
"""
import sys
import os
from datetime import datetime, timedelta
import random

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shared.database import db
from shared.models import (
    User, Restaurant, Category, Product,
    Order, OrderItem, PaymentType, OrderStatus
)


def create_demo_data():
    print("Создание таблиц БД...")
    db.create_all()

    session = db.get_session()

    try:
        print("Очистка существующих данных...")
        session.query(OrderItem).delete()
        session.query(Order).delete()
        session.query(Product).delete()
        session.query(Category).delete()
        session.query(User).delete()
        session.query(Restaurant).delete()
        session.commit()

        print("Создание ресторана...")
        restaurant = Restaurant(
            name="Вкусная еда",
            address="г. Ташкент, ул. Навои 15",
            phone="+998901234567",
            working_hours_start="09:00",
            working_hours_end="23:00",
            is_active=True
        )
        session.add(restaurant)
        session.flush()

        print("Создание категорий...")
        categories_data = [
            {"name": "Первые блюда", "name_uz": "Birinchi taomlar", "emoji": "🍲", "sort_order": 1},
            {"name": "Вторые блюда", "name_uz": "Ikkinchi taomlar", "emoji": "🍖", "sort_order": 2},
            {"name": "Салаты", "name_uz": "Salatlar", "emoji": "🥗", "sort_order": 3},
            {"name": "Напитки", "name_uz": "Ichimliklar", "emoji": "🥤", "sort_order": 4},
            {"name": "Десерты", "name_uz": "Shirinliklar", "emoji": "🍰", "sort_order": 5},
        ]

        categories = []
        for cat_data in categories_data:
            category = Category(
                name=cat_data["name"],
                name_uz=cat_data["name_uz"],
                emoji=cat_data["emoji"],
                sort_order=cat_data["sort_order"],
                restaurant_id=restaurant.id
            )
            session.add(category)
            categories.append(category)

        session.flush()

        print("Создание товаров...")
        products_data = [
            {"name": "Лагман", "name_uz": "Lag'mon", "description": "Традиционное узбекское блюдо с лапшой и мясом", "description_uz": "An'anaviy o'zbek taomi", "price": 35000, "category": 0},
            {"name": "Шурпа", "name_uz": "Shorva", "description": "Наваристый мясной суп", "description_uz": "Go'shtli sho'rva", "price": 25000, "category": 0},
            {"name": "Мастава", "name_uz": "Mastava", "description": "Рисовый суп с мясом", "description_uz": "Go'shtli guruch sho'rva", "price": 28000, "category": 0},

            {"name": "Плов", "name_uz": "Osh", "description": "Классический узбекский плов", "description_uz": "O'zbek milliy taomi", "price": 40000, "category": 1},
            {"name": "Манты", "name_uz": "Manti", "description": "Паровые манты с мясом", "description_uz": "Bug'da pishirilgan manti", "price": 30000, "category": 1},
            {"name": "Шашлык", "name_uz": "Kabob", "description": "Сочный шашлык из баранины", "description_uz": "Qo'y go'shtidan kabob", "price": 45000, "category": 1},
            {"name": "Самса", "name_uz": "Somsa", "description": "Самса с мясом", "description_uz": "Go'shtli somsa", "price": 8000, "category": 1},

            {"name": "Ачичук", "name_uz": "Achichuk", "description": "Салат из помидоров и лука", "description_uz": "Pomidor va piyoz salati", "price": 15000, "category": 2},
            {"name": "Оливье", "name_uz": "Olivye", "description": "Классический салат Оливье", "description_uz": "Olivye salati", "price": 20000, "category": 2},
            {"name": "Цезарь", "name_uz": "Sezar", "description": "Салат Цезарь с курицей", "description_uz": "Tovuqli Sezar salati", "price": 28000, "category": 2},

            {"name": "Чай", "name_uz": "Choy", "description": "Зеленый чай", "description_uz": "Ko'k choy", "price": 5000, "category": 3},
            {"name": "Кока-Кола", "name_uz": "Coca-Cola", "description": "Кока-Кола 0.5л", "description_uz": "Coca-Cola 0.5l", "price": 10000, "category": 3},
            {"name": "Сок", "name_uz": "Sharbat", "description": "Натуральный сок 1л", "description_uz": "Tabiiy sharbat 1l", "price": 15000, "category": 3},
            {"name": "Айран", "name_uz": "Ayron", "description": "Свежий айран", "description_uz": "Yangi ayron", "price": 8000, "category": 3},

            {"name": "Наполеон", "name_uz": "Napoleon", "description": "Торт Наполеон", "description_uz": "Napoleon torti", "price": 25000, "category": 4},
            {"name": "Чак-чак", "name_uz": "Chak-chak", "description": "Традиционная восточная сладость", "description_uz": "An'anaviy sharq shirinligi", "price": 20000, "category": 4},
            {"name": "Пахлава", "name_uz": "Paxlava", "description": "Медовая пахлава", "description_uz": "Asalli paxlava", "price": 18000, "category": 4},
        ]

        for prod_data in products_data:
            product = Product(
                name=prod_data["name"],
                name_uz=prod_data["name_uz"],
                description=prod_data["description"],
                description_uz=prod_data["description_uz"],
                price=prod_data["price"],
                category_id=categories[prod_data["category"]].id,
                is_available=True,
                sort_order=0
            )
            session.add(product)

        session.flush()

        print("Создание тестовых пользователей...")
        users_data = [
            {"telegram_id": 123456789, "name": "Алиша", "phone": "+998901111111", "language": "uz"},
            {"telegram_id": 987654321, "name": "Дмитрий", "phone": "+998902222222", "language": "ru"},
            {"telegram_id": 555555555, "name": "Шахло", "phone": "+998903333333", "language": "uz"},
        ]

        users = []
        for user_data in users_data:
            user = User(
                telegram_id=user_data["telegram_id"],
                name=user_data["name"],
                phone=user_data["phone"],
                language=user_data["language"],
                is_admin=False
            )
            session.add(user)
            users.append(user)

        session.flush()

        print("Создание тестовых заказов...")
        all_products = session.query(Product).all()
        statuses = [OrderStatus.NEW, OrderStatus.CONFIRMED, OrderStatus.PREPARING, OrderStatus.DELIVERING, OrderStatus.COMPLETED]

        for i in range(10):
            user = random.choice(users)
            status = random.choice(statuses)
            payment_type = random.choice([PaymentType.CASH, PaymentType.CARD_ON_DELIVERY])

            order_date = datetime.now() - timedelta(days=random.randint(0, 7))

            order = Order(
                user_id=user.id,
                status=status,
                payment_type=payment_type,
                delivery_address=f"г. Ташкент, ул. Тестовая {random.randint(1, 100)}",
                delivery_date=(order_date + timedelta(days=1)).strftime("%Y-%m-%d"),
                delivery_time=f"{random.randint(10, 20)}:00",
                total_amount=0,
                delivery_price=15000,
                created_at=order_date
            )
            session.add(order)
            session.flush()

            num_items = random.randint(2, 5)
            total = 0

            for _ in range(num_items):
                product = random.choice(all_products)
                quantity = random.randint(1, 3)

                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    product_price=product.price,
                    quantity=quantity
                )
                session.add(order_item)
                total += product.price * quantity

            order.total_amount = total

        session.commit()
        print("✅ Тестовые данные успешно созданы!")
        print(f"- Ресторанов: 1")
        print(f"- Категорий: {len(categories)}")
        print(f"- Товаров: {len(products_data)}")
        print(f"- Пользователей: {len(users)}")
        print(f"- Заказов: 10")

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    create_demo_data()
