#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для проверки БД
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shared.database import db
from shared.models import User, Category, Product, Order

print("Проверка подключения к БД...")

session = db.get_session()
try:
    print("\n=== КАТЕГОРИИ ===")
    categories = session.query(Category).all()
    print(f"Найдено категорий: {len(categories)}")
    for cat in categories:
        print(f"  - {cat.emoji} {cat.name} (ID: {cat.id})")

    print("\n=== ТОВАРЫ ===")
    products = session.query(Product).all()
    print(f"Найдено товаров: {len(products)}")
    for prod in products[:5]:
        print(f"  - {prod.name} - {prod.price} сум (Категория ID: {prod.category_id})")
    if len(products) > 5:
        print(f"  ... и еще {len(products) - 5} товаров")

    print("\n=== ПОЛЬЗОВАТЕЛИ ===")
    users = session.query(User).all()
    print(f"Найдено пользователей: {len(users)}")
    for user in users:
        print(f"  - {user.name} ({user.telegram_id})")

    print("\n=== ЗАКАЗЫ ===")
    orders = session.query(Order).all()
    print(f"Найдено заказов: {len(orders)}")
    for order in orders[:5]:
        print(f"  - Заказ #{order.id} - {order.status.value} - {order.total_amount} сум")
    if len(orders) > 5:
        print(f"  ... и еще {len(orders) - 5} заказов")

    print("\n✅ БД работает корректно!")

except Exception as e:
    print(f"\n❌ Ошибка при работе с БД: {e}")
    import traceback
    traceback.print_exc()

finally:
    session.close()
