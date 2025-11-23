# 📦 Руководство по установке

## Системные требования

- Python 3.8 или выше
- pip (менеджер пакетов Python)
- 100 МБ свободного места на диске
- Доступ к интернету для установки зависимостей

## Пошаговая установка

### 1. Подготовка окружения

#### Windows:
```bash
# Проверка версии Python
python --version

# Создание виртуального окружения
python -m venv venv

# Активация
venv\Scripts\activate
```

#### Linux/Mac:
```bash
# Проверка версии Python
python3 --version

# Создание виртуального окружения
python3 -m venv venv

# Активация
source venv/bin/activate
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

Если возникают проблемы, попробуйте обновить pip:
```bash
pip install --upgrade pip
```

### 3. Создание Telegram бота

1. Откройте Telegram и найдите @BotFather
2. Отправьте команду `/newbot`
3. Следуйте инструкциям:
   - Введите имя бота (например: My Delivery Bot)
   - Введите username бота (например: my_delivery_bot)
4. Скопируйте полученный токен

### 4. Получение Admin ID

1. Найдите в Telegram бота @userinfobot
2. Отправьте ему `/start`
3. Скопируйте ваш ID

### 5. Настройка конфигурации

Создайте файл `.env` из примера:
```bash
cp .env.example .env
```

Откройте `.env` и заполните:
```env
BOT_TOKEN=ваш_токен_от_BotFather
ADMIN_IDS=ваш_telegram_id

# Остальное можно оставить по умолчанию
DATABASE_URL=sqlite:///delivery.db
DELIVERY_PRICE=15000
MIN_ORDER_AMOUNT=50000
WORKING_HOURS_START=09:00
WORKING_HOURS_END=23:00
ENABLE_MULTILANG=True
DEFAULT_LANG=ru

# Для Django
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 6. Инициализация базы данных

```bash
python demo_data.py
```

Эта команда:
- Создаст все необходимые таблицы
- Добавит тестовые данные (категории, товары, заказы)

### 7. Запуск приложения

#### Запуск бота (в первом терминале):
```bash
python bot/main.py
```

Вы должны увидеть:
```
Создание таблиц БД...
БД готова
Бот запущен
```

#### Запуск веб-панели (во втором терминале):
```bash
python manage.py runserver
```

Откройте браузер: http://127.0.0.1:8000

## Проверка установки

### Тест бота:
1. Найдите вашего бота в Telegram
2. Отправьте `/start`
3. Пройдите регистрацию
4. Попробуйте просмотреть каталог

### Тест веб-панели:
1. Откройте http://127.0.0.1:8000
2. Перейдите в раздел "Заказы"
3. Проверьте наличие тестовых данных

## Возможные проблемы

### Ошибка: "ModuleNotFoundError"
```bash
pip install -r requirements.txt --force-reinstall
```

### Ошибка: "BOT_TOKEN не установлен"
Проверьте файл `.env` и убедитесь, что токен указан без кавычек:
```
BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
```

### Ошибка подключения к БД
Убедитесь, что файл `delivery.db` создан:
```bash
python demo_data.py
```

### Порт 8000 занят
Используйте другой порт:
```bash
python manage.py runserver 8080
```

## Настройка для production

### 1. Замените SQLite на PostgreSQL:

Установите PostgreSQL и создайте БД:
```bash
pip install psycopg2-binary
```

В `.env`:
```
DATABASE_URL=postgresql://user:password@localhost/delivery_db
```

### 2. Отключите DEBUG:
```
DEBUG=False
```

### 3. Настройте ALLOWED_HOSTS:
```
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

### 4. Используйте gunicorn для Django:
```bash
pip install gunicorn
gunicorn web.wsgi:application
```

### 5. Запускайте бота через systemd или supervisor

## Деинсталляция

```bash
# Деактивировать venv
deactivate

# Удалить папку проекта
rm -rf delivery-bot-system
```

## Получение помощи

При возникновении проблем:
1. Проверьте логи бота в терминале
2. Убедитесь, что все зависимости установлены
3. Проверьте файл `.env`
4. Проверьте версию Python (должна быть 3.8+)
