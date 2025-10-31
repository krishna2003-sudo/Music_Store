"""
URL configuration for musicstore project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# musicstore_project/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Remove the default Django admin access, as requested
    # path('admin/', admin.site.urls), 

    # Custom Admin/Account URLs (Login, Signup, Custom Admin Dashboard Access)
    path('accounts/', include('accounts.urls')), 

    # Main Store/E-commerce URLs (Home, Products, Cart, Checkout)
    path('', include('store.urls')), 
]

# For serving media files (like product images) during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)