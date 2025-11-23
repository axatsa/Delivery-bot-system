import re
from datetime import datetime, date


def validate_phone(phone: str) -> bool:
    pattern = r'^\+?[1-9]\d{1,14}$'
    return bool(re.match(pattern, phone.replace(' ', '').replace('-', '')))


def validate_date(date_str: str) -> bool:
    try:
        parsed_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        return parsed_date >= date.today()
    except ValueError:
        return False


def validate_time(time_str: str) -> bool:
    try:
        datetime.strptime(time_str, '%H:%M')
        return True
    except ValueError:
        return False


def validate_datetime(date_str: str, time_str: str) -> bool:
    """Проверяет что дата и время не в прошлом"""
    try:
        parsed_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        parsed_time = datetime.strptime(time_str, '%H:%M').time()
        delivery_datetime = datetime.combine(parsed_date, parsed_time)

        return delivery_datetime > datetime.now()
    except ValueError:
        return False


def is_working_hours(time_str: str, start: str = '09:00', end: str = '23:00') -> bool:
    try:
        time_obj = datetime.strptime(time_str, '%H:%M').time()
        start_obj = datetime.strptime(start, '%H:%M').time()
        end_obj = datetime.strptime(end, '%H:%M').time()
        return start_obj <= time_obj <= end_obj
    except ValueError:
        return False
