# accounts/urls.py (Create this file)

from django.urls import path
from . import views

urlpatterns = [
    # General User Authentication
    path('login/', views.user_login, name='login'),
    path('signup/', views.user_signup, name='signup'),
    path('logout/', views.user_logout, name='logout'),

    # Custom Admin Login
    path('admin/login/', views.admin_login, name='admin_login'),
   
]