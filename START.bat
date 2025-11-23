@echo off
chcp 65001 >nul
echo ========================================
echo   🚀 Delivery Bot System - Quick Start
echo ========================================
echo.

if not exist .env (
    echo ⚠️  Файл .env не найден!
    echo Копирую .env.example в .env...
    copy .env.example .env
    echo.
    echo ✅ Файл .env создан. Отредактируйте его и укажите BOT_TOKEN!
    echo.
    pause
    exit
)

if not exist delivery.db (
    echo 📊 База данных не найдена. Создаю и заполняю тестовыми данными...
    python demo_data.py
    echo.
)

echo Выберите действие:
echo 1 - Запустить бота
echo 2 - Запустить веб-панель
echo 3 - Заполнить БД заново
echo 0 - Выход
echo.
set /p choice="Ваш выбор: "

if "%choice%"=="1" (
    echo.
    echo 🤖 Запуск бота...
    python bot/main.py
) else if "%choice%"=="2" (
    echo.
    echo 🌐 Запуск веб-панели...
    echo Откройте браузер: http://127.0.0.1:8000
    python manage.py runserver
) else if "%choice%"=="3" (
    echo.
    echo 📊 Заполнение БД...
    python demo_data.py
    pause
) else (
    echo Выход
)
