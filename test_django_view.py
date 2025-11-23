#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'web.settings')
django.setup()

from shared.database import db
from shared.models import Category, Product

print("=== Django View Test ===\n")

# Имитируем что происходит в views.py
session = db.get_session()
try:
    print("1. Запрос категорий из БД...")
    categories = session.query(Category).order_by(Category.sort_order).limit(6).all()
    print(f"   Найдено: {len(categories)}")

    print("\n2. Преобразование в словари...")
    categories_data = [
        {
            'id': cat.id,
            'name': cat.name,
            'name_uz': cat.name_uz,
            'emoji': cat.emoji
        }
        for cat in categories
    ]
    print(f"   Преобразовано: {len(categories_data)}")

    print("\n3. Данные категорий:")
    for cat in categories_data:
        print(f"   - ID: {cat['id']}, Название: {cat['name']}")

    print("\n4. Запрос товаров из БД...")
    products = session.query(Product).filter_by(is_available=True).order_by(Product.created_at.desc()).limit(8).all()
    print(f"   Найдено: {len(products)}")

    print("\n5. Преобразование товаров...")
    products_data = [
        {
            'id': prod.id,
            'name': prod.name,
            'price': prod.price,
        }
        for prod in products
    ]
    print(f"   Преобразовано: {len(products_data)}")

    print("\n6. Данные товаров (первые 3):")
    for prod in products_data[:3]:
        print(f"   - ID: {prod['id']}, Название: {prod['name']}, Цена: {prod['price']}")

    print("\n✅ Все работает! Данные есть.")
    print(f"\nКонтекст для шаблона:")
    print(f"   categories: {len(categories_data)} элементов")
    print(f"   products: {len(products_data)} элементов")

except Exception as e:
    print(f"\n❌ ОШИБКА: {e}")
    import traceback
    traceback.print_exc()
finally:
    session.close()
