#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shared.database import db
from shared.models import Category, Product

print("=== TEST VIEWS ===")

session = db.get_session()
try:
    print("\nКатегории из БД:")
    categories = session.query(Category).order_by(Category.sort_order).limit(6).all()
    print(f"Количество: {len(categories)}")

    # Преобразуем как в views.py
    categories_data = [
        {
            'id': cat.id,
            'name': cat.name,
            'name_uz': cat.name_uz,
            'emoji': cat.emoji
        }
        for cat in categories
    ]

    print(f"После преобразования: {len(categories_data)}")
    for cat in categories_data:
        print(f"  ID: {cat['id']}, Name: {cat['name']}")

    print("\nТовары из БД:")
    products = session.query(Product).filter_by(is_available=True).order_by(Product.created_at.desc()).limit(8).all()
    print(f"Количество: {len(products)}")

    products_data = [
        {
            'id': prod.id,
            'name': prod.name,
            'price': prod.price,
        }
        for prod in products
    ]

    print(f"После преобразования: {len(products_data)}")
    for prod in products_data[:3]:
        print(f"  ID: {prod['id']}, Name: {prod['name']}, Price: {prod['price']}")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    session.close()

print("\nTest OK!")
