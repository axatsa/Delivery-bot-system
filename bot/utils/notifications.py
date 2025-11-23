from aiogram import Bot
from loguru import logger
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from shared.helpers import format_order
from bot.config import ADMIN_IDS


async def notify_admins(bot: Bot, message: str):
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, message)
        except Exception as e:
            logger.error(f"Failed to notify admin {admin_id}: {e}")


async def notify_order_status_change(bot: Bot, user_id: int, order, lang: str = 'ru'):
    try:
        message = format_order(order, lang)
        await bot.send_message(user_id, f"🔔 Статус вашего заказа изменен!\n\n{message}")
    except Exception as e:
        logger.error(f"Failed to notify user {user_id}: {e}")


async def notify_new_order(bot: Bot, order):
    message = f"🆕 НОВЫЙ ЗАКАЗ #{order.id}\n\n"
    message += f"Клиент: {order.user.name} ({order.user.phone})\n"
    message += f"Адрес: {order.delivery_address}\n"
    message += f"Время доставки: {order.delivery_date} {order.delivery_time}\n"
    message += f"Оплата: {order.payment_type.value}\n\n"

    for item in order.items:
        message += f"• {item.product_name} x{item.quantity}\n"

    message += f"\nСумма: {order.total_amount + order.delivery_price} сум"

    await notify_admins(bot, message)
