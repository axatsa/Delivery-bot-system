from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('orders/', views.orders_view, name='orders'),
    path('analytics/', views.analytics, name='analytics'),
    path('export-orders/', views.export_orders, name='export_orders'),
    path('api/orders/<int:order_id>/status/', views.update_order_status, name='update_order_status'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
