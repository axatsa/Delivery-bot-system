# 📡 API Документация

## Веб-эндпоинты

Все эндпоинты возвращают HTML страницы (не REST API).

### Публичные страницы

#### GET `/`
Главная страница

**Ответ:**
- Список категорий (до 6)
- Список новых товаров (до 8)

---

#### GET `/catalog/`
Каталог товаров

**Query параметры:**
- `category` (опционально) - ID категории для фильтрации

**Ответ:**
- Список всех категорий
- Список товаров (все или отфильтрованные)

---

### Админ-панель

#### GET `/dashboard/`
Главный дашборд

**Ответ:**
- Общее количество заказов
- Количество новых заказов
- Общее количество пользователей
- Общее количество товаров
- Заказы за сегодня
- Заказы за неделю
- 10 последних заказов

---

#### GET `/orders/`
Список всех заказов

**Query параметры:**
- `status` (опционально) - фильтр по статусу (new, confirmed, preparing, delivering, completed, cancelled)

**Ответ:**
- Таблица заказов с информацией о клиентах, адресах, суммах

---

#### GET `/analytics/`
Страница аналитики

**Ответ:**
- Общая выручка (сумма всех completed заказов)
- Распределение заказов по статусам

---

#### GET `/export-orders/`
Экспорт заказов в Excel

**Ответ:**
- Excel файл (.xlsx) со всеми заказами
- Колонки: ID, Клиент, Телефон, Адрес, Дата доставки, Статус, Сумма, Создан

---

### AJAX API

#### POST `/api/orders/<order_id>/status/`
Обновление статуса заказа

**Параметры:**
- `status` - новый статус (new, confirmed, preparing, delivering, completed, cancelled)

**Ответ:**
```json
{
    "success": true
}
```

**Ошибка:**
```json
{
    "success": false,
    "error": "Order not found"
}
```

---

## База данных (SQLAlchemy модели)

### User
```python
{
    "id": int,
    "telegram_id": int,
    "name": str,
    "phone": str,
    "language": str,  # "ru" или "uz"
    "is_admin": bool,
    "created_at": datetime
}
```

### Category
```python
{
    "id": int,
    "name": str,
    "name_uz": str,
    "emoji": str,
    "restaurant_id": int,
    "sort_order": int
}
```

### Product
```python
{
    "id": int,
    "name": str,
    "name_uz": str,
    "description": str,
    "description_uz": str,
    "price": float,
    "category_id": int,
    "photo_url": str,
    "is_available": bool,
    "sort_order": int,
    "created_at": datetime
}
```

### Order
```python
{
    "id": int,
    "user_id": int,
    "status": OrderStatus,  # enum
    "payment_type": PaymentType,  # enum
    "delivery_address": str,
    "delivery_date": str,
    "delivery_time": str,
    "total_amount": float,
    "delivery_price": float,
    "comment": str,
    "created_at": datetime,
    "updated_at": datetime
}
```

### OrderItem
```python
{
    "id": int,
    "order_id": int,
    "product_id": int,
    "product_name": str,
    "product_price": float,
    "quantity": int
}
```

---

## Enums

### OrderStatus
- `NEW` - Новый заказ
- `CONFIRMED` - Подтвержден администратором
- `PREPARING` - Готовится
- `DELIVERING` - Доставляется курьером
- `COMPLETED` - Выполнен
- `CANCELLED` - Отменен

### PaymentType
- `CASH` - Наличные курьеру
- `CARD_ON_DELIVERY` - Карта при получении

---

## Работа с БД напрямую

### Получение сессии
```python
from shared.database import db

session = db.get_session()
try:
    # ваш код
    session.commit()
finally:
    session.close()
```

### Использование контекстного менеджера
```python
from shared.database import db

with db.session_scope() as session:
    # автоматический commit/rollback
    user = session.query(User).first()
```

---

## Telegram Bot Handlers

### Команды

- `/start` - Начало работы, регистрация
- `/menu` - Главное меню
- `/admin` - Админ-панель (только для ADMIN_IDS)

### Callback данные

#### Категории
- `cat_{category_id}` - Открыть категорию
- `catalog` - Вернуться к списку категорий

#### Товары
- `prod_{product_id}` - Посмотреть товар
- `add_{product_id}` - Добавить в корзину

#### Корзина
- `view_cart` - Посмотреть корзину
- `clear_cart` - Очистить корзину
- `checkout` - Оформить заказ

#### Количество
- `qty_inc_{product_id}` - Увеличить количество
- `qty_dec_{product_id}` - Уменьшить количество
- `qty_confirm_{product_id}_{quantity}` - Подтвердить количество

#### Оплата
- `pay_cash` - Оплата наличными
- `pay_card` - Оплата картой курьеру

#### Язык
- `lang_ru` - Русский язык
- `lang_uz` - Узбекский язык

#### Навигация
- `main_menu` - Главное меню
- `back` - Назад

---

## Валидация

### Телефон
- Формат: `+[1-9][0-9]{1,14}`
- Пример: `+998901234567`

### Дата
- Формат: `YYYY-MM-DD`
- Пример: `2024-11-25`

### Время
- Формат: `HH:MM`
- Пример: `14:30`
- Проверка рабочего времени: должно быть между `WORKING_HOURS_START` и `WORKING_HOURS_END`

### Заказ
- Минимальная сумма: `MIN_ORDER_AMOUNT` (по умолчанию 50000)
- Доставка: `DELIVERY_PRICE` (по умолчанию 15000)

---

## Уведомления

### Уведомления клиентам
Клиент получает уведомление в боте при:
- Изменении статуса заказа

### Уведомления администраторам
Администраторы (ADMIN_IDS) получают уведомление при:
- Создании нового заказа

---

## Константы и настройки

Все константы определены в `shared/constants.py` и могут быть изменены через `.env` файл.

```python
BOT_TOKEN            # Токен бота
ADMIN_IDS            # Список ID администраторов
DATABASE_URL         # URL базы данных
DELIVERY_PRICE       # Стоимость доставки
MIN_ORDER_AMOUNT     # Минимальная сумма заказа
WORKING_HOURS_START  # Начало работы
WORKING_HOURS_END    # Конец работы
ENABLE_MULTILANG     # Включить мультиязычность
DEFAULT_LANG         # Язык по умолчанию
```
