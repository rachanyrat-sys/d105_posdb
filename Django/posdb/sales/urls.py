from django.urls import path
from . import views

urlpatterns = [
    # ── ផ្នែកគ្រប់គ្រងផលិតផល (Products) ──────────────────────────────────
    path('products/', views.product_list, name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),

    # ── ផ្នែកគ្រប់គ្រងការបញ្ជាទិញ (Orders) ────────────────────────────────
    path('orders/', views.order_list, name='order_list'),
    path('orders/new/', views.create_order, name='create_order'),
    path('orders/mine/', views.my_orders, name='my_orders'),
    path('orders/<int:pk>/items/', views.add_item, name='add_item'),
    
    # ── បន្ថែម URL នេះដើម្បីដោះស្រាយបញ្ហា NoReverseMatch ─────────────────
    path('orders/<int:pk>/cancel/', views.cancel_order, name='cancel_order'),
]