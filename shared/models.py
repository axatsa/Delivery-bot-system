from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class PaymentType(enum.Enum):
    CASH = 'cash'
    CARD_ON_DELIVERY = 'card_on_delivery'


class OrderStatus(enum.Enum):
    NEW = 'new'
    CONFIRMED = 'confirmed'
    PREPARING = 'preparing'
    DELIVERING = 'delivering'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    language = Column(String(2), default='ru')
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    orders = relationship('Order', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<User {self.name} ({self.telegram_id})>"


class Restaurant(Base):
    __tablename__ = 'restaurants'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    address = Column(Text)
    phone = Column(String(20))
    working_hours_start = Column(String(5), default='09:00')
    working_hours_end = Column(String(5), default='23:00')
    is_active = Column(Boolean, default=True)

    categories = relationship('Category', back_populates='restaurant', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Restaurant {self.name}>"


class Category(Base):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    name_uz = Column(String(255))
    emoji = Column(String(10), default='📦')
    restaurant_id = Column(Integer, ForeignKey('restaurants.id', ondelete='CASCADE'))
    sort_order = Column(Integer, default=0)

    restaurant = relationship('Restaurant', back_populates='categories')
    products = relationship('Product', back_populates='category', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Category {self.name}>"


class Product(Base):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    name_uz = Column(String(255))
    description = Column(Text)
    description_uz = Column(Text)
    price = Column(Float, nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id', ondelete='CASCADE'))
    photo_url = Column(String(500))
    is_available = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    category = relationship('Category', back_populates='products')
    order_items = relationship('OrderItem', back_populates='product')

    def __repr__(self):
        return f"<Product {self.name} - {self.price}>"


class Order(Base):
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.NEW)
    payment_type = Column(Enum(PaymentType), default=PaymentType.CASH)
    delivery_address = Column(Text, nullable=False)
    delivery_date = Column(String(20))
    delivery_time = Column(String(20))
    total_amount = Column(Float, nullable=False)
    delivery_price = Column(Float, default=0)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship('User', back_populates='orders')
    items = relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Order #{self.id} - {self.status.value}>"


class OrderItem(Base):
    __tablename__ = 'order_items'

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id', ondelete='CASCADE'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id', ondelete='SET NULL'), nullable=True)
    product_name = Column(String(255), nullable=False)
    product_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)

    order = relationship('Order', back_populates='items')
    product = relationship('Product', back_populates='order_items')

    @property
    def subtotal(self):
        return self.product_price * self.quantity

    def __repr__(self):
        return f"<OrderItem {self.product_name} x{self.quantity}>"


class DeliveryInfo(Base):
    __tablename__ = 'delivery_info'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    address = Column(Text, nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<DeliveryInfo {self.address}>"
