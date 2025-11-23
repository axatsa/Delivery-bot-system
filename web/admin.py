from django.contrib import admin
from sqlalchemy.orm import Session
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import db
from shared.models import User, Category, Product, Order, OrderItem, Restaurant


class SQLAlchemyModelAdmin:
    """
    Базовый класс для интеграции SQLAlchemy моделей с Django Admin
    Не используется напрямую - для референса
    """
    pass


admin.site.site_header = "Delivery Bot Admin"
admin.site.site_title = "Delivery Bot"
admin.site.index_title = "Управление системой доставки"
