from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import db
from shared.models import User, Category, Product, Order, OrderItem, OrderStatus
from openpyxl import Workbook


def index(request):
    """Главная страница"""
    session = db.get_session()
    try:
        categories = session.query(Category).order_by(Category.sort_order).limit(6).all()
        products = session.query(Product).filter_by(is_available=True).order_by(Product.created_at.desc()).limit(8).all()

        print(f"[INDEX] Categories found: {len(categories)}")
        print(f"[INDEX] Products found: {len(products)}")

        # Преобразуем в словари для безопасного использования в шаблоне
        categories_data = [
            {
                'id': cat.id,
                'name': cat.name,
                'name_uz': cat.name_uz,
                'emoji': cat.emoji
            }
            for cat in categories
        ]

        products_data = [
            {
                'id': prod.id,
                'name': prod.name,
                'name_uz': prod.name_uz,
                'price': prod.price,
                'photo_url': prod.photo_url,
                'description': prod.description,
                'is_available': prod.is_available
            }
            for prod in products
        ]

        print(f"[INDEX] Categories data: {len(categories_data)}")
        print(f"[INDEX] Products data: {len(products_data)}")

        context = {
            'categories': categories_data,
            'products': products_data
        }

        print(f"[INDEX] Context: categories={len(context['categories'])}, products={len(context['products'])}")

        return render(request, 'index.html', context)
    except Exception as e:
        print(f"[INDEX] ERROR: {e}")
        import traceback
        traceback.print_exc()
        return render(request, 'index.html', {
            'categories': [],
            'products': []
        })
    finally:
        session.close()


def catalog(request):
    """Страница каталога"""
    session = db.get_session()
    try:
        category_id = request.GET.get('category')

        categories = session.query(Category).order_by(Category.sort_order).all()

        if category_id:
            products = session.query(Product).filter_by(
                category_id=int(category_id),
                is_available=True
            ).order_by(Product.sort_order).all()
        else:
            products = session.query(Product).filter_by(
                is_available=True
            ).order_by(Product.created_at.desc()).all()

        # Преобразуем в словари
        categories_data = [
            {
                'id': cat.id,
                'name': cat.name,
                'name_uz': cat.name_uz,
                'emoji': cat.emoji
            }
            for cat in categories
        ]

        products_data = [
            {
                'id': prod.id,
                'name': prod.name,
                'name_uz': prod.name_uz,
                'price': prod.price,
                'photo_url': prod.photo_url,
                'description': prod.description,
                'is_available': prod.is_available
            }
            for prod in products
        ]

        context = {
            'categories': categories_data,
            'products': products_data,
            'selected_category': int(category_id) if category_id else None
        }

        return render(request, 'catalog.html', context)
    except Exception as e:
        print(f"Error in catalog view: {e}")
        import traceback
        traceback.print_exc()
        return render(request, 'catalog.html', {
            'categories': [],
            'products': [],
            'selected_category': None
        })
    finally:
        session.close()


def dashboard(request):
    """Админ дашборд"""
    session = db.get_session()
    try:
        total_orders = session.query(Order).count()
        new_orders = session.query(Order).filter_by(status=OrderStatus.NEW).count()
        total_users = session.query(User).count()
        total_products = session.query(Product).count()

        today = datetime.now().date()
        today_orders = session.query(Order).filter(
            Order.created_at >= datetime.combine(today, datetime.min.time())
        ).count()

        week_ago = datetime.now() - timedelta(days=7)
        week_orders = session.query(Order).filter(
            Order.created_at >= week_ago
        ).count()

        recent_orders = session.query(Order).order_by(Order.created_at.desc()).limit(10).all()

        context = {
            'total_orders': total_orders,
            'new_orders': new_orders,
            'total_users': total_users,
            'total_products': total_products,
            'today_orders': today_orders,
            'week_orders': week_orders,
            'recent_orders': list(recent_orders),
        }

        return render(request, 'dashboard.html', context)
    except Exception as e:
        print(f"Error in dashboard view: {e}")
        return render(request, 'dashboard.html', {
            'total_orders': 0,
            'new_orders': 0,
            'total_users': 0,
            'total_products': 0,
            'today_orders': 0,
            'week_orders': 0,
            'recent_orders': [],
        })
    finally:
        session.close()


def orders_view(request):
    """Страница заказов"""
    session = db.get_session()
    try:
        status_filter = request.GET.get('status')

        if status_filter:
            orders = session.query(Order).filter_by(status=OrderStatus[status_filter.upper()]).order_by(Order.created_at.desc()).all()
        else:
            orders = session.query(Order).order_by(Order.created_at.desc()).all()

        context = {
            'orders': list(orders),
            'status_filter': status_filter,
            'order_statuses': OrderStatus
        }

        return render(request, 'orders.html', context)
    except Exception as e:
        print(f"Error in orders view: {e}")
        return render(request, 'orders.html', {
            'orders': [],
            'status_filter': status_filter,
            'order_statuses': OrderStatus
        })
    finally:
        session.close()


def analytics(request):
    """Страница аналитики"""
    session = db.get_session()
    try:
        total_revenue = 0
        completed_orders = session.query(Order).filter_by(status=OrderStatus.COMPLETED).all()

        for order in completed_orders:
            total_revenue += order.total_amount + order.delivery_price

        orders_by_status = {}
        for status in OrderStatus:
            count = session.query(Order).filter_by(status=status).count()
            orders_by_status[status.value] = count

        context = {
            'total_revenue': total_revenue,
            'orders_by_status': orders_by_status,
        }

        return render(request, 'analytics.html', context)
    except Exception as e:
        print(f"Error in analytics view: {e}")
        return render(request, 'analytics.html', {
            'total_revenue': 0,
            'orders_by_status': {},
        })
    finally:
        session.close()


def export_orders(request):
    """Экспорт заказов в Excel"""
    session = db.get_session()
    try:
        orders = session.query(Order).order_by(Order.created_at.desc()).all()

        wb = Workbook()
        ws = wb.active
        ws.title = "Orders"

        headers = ['ID', 'Клиент', 'Телефон', 'Адрес', 'Дата доставки', 'Статус', 'Сумма', 'Создан']
        ws.append(headers)

        for order in orders:
            ws.append([
                order.id,
                order.user.name,
                order.user.phone,
                order.delivery_address,
                f"{order.delivery_date} {order.delivery_time}",
                order.status.value,
                order.total_amount + order.delivery_price,
                order.created_at.strftime('%Y-%m-%d %H:%M')
            ])

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename=orders_{datetime.now().strftime("%Y%m%d")}.xlsx'
        wb.save(response)

        return response
    finally:
        session.close()


def update_order_status(request, order_id):
    """Обновление статуса заказа (AJAX)"""
    if request.method == 'POST':
        new_status = request.POST.get('status')

        session = db.get_session()
        try:
            order = session.query(Order).filter_by(id=order_id).first()

            if order:
                order.status = OrderStatus[new_status.upper()]
                session.commit()
                return JsonResponse({'success': True})
            else:
                return JsonResponse({'success': False, 'error': 'Order not found'})
        finally:
            session.close()

    return JsonResponse({'success': False})
