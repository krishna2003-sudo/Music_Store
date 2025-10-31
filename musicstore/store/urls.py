# store/urls.py (Update this file)

from django.urls import path
from . import views

urlpatterns = [
    # --- Frontend/Store URLs ---
    path('', views.home, name='home'),
    path('shop/', views.product_list, name='product_list'),
path('product/<int:pk>/', views.product_detail, name='product_detail'),
path('shop/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    # --- Custom Admin Dashboard URLs ---
    path('admin/', views.admin_dashboard, name='admin_dashboard'),

    # Product CRUD (existing)
    path('admin/products/', views.admin_product_list, name='admin_product_list'),
    path('admin/products/add/', views.admin_product_create, name='admin_product_create'),
    path('admin/products/edit/<int:pk>/', views.admin_product_update, name='admin_product_update'),
    path('admin/products/delete/<int:pk>/', views.admin_product_delete, name='admin_product_delete'),
    
    # Category CRUD (existing)
    path('admin/categories/', views.admin_category_list, name='admin_category_list'),
    path('admin/categories/add/', views.admin_category_create, name='admin_category_create'),
    path('admin/categories/edit/<int:pk>/', views.admin_category_update, name='admin_category_update'),
    path('admin/categories/delete/<int:pk>/', views.admin_category_delete, name='admin_category_delete'),

    # Order Management (Add these new paths)
    path('admin/orders/', views.admin_order_list, name='admin_order_list'),
    path('admin/orders/<int:pk>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin/orders/delete/<int:pk>/', views.admin_order_delete, name='admin_order_delete'),
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:pk>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('order_complete/', views.order_complete, name='order_complete'),
]