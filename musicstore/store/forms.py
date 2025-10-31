# store/forms.py - FINAL CONSOLIDATED VERSION

from django import forms
from .models import Product, Category, Order
from django.contrib.auth.models import User # Required for context, but not strictly for form logic

# --- 1. Admin/Product Forms ---

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'price', 'image', 'stock', 'is_available']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug']
        widgets = {
            'slug': forms.TextInput(attrs={'placeholder': 'e.g., guitars-acoustic'}),
        }

class OrderStatusForm(forms.ModelForm):
    """Form used by Admin to update order status and payment flag."""
    class Meta:
        model = Order
        fields = ['status', 'paid']

# --- 2. Checkout Form ---

class CheckoutForm(forms.ModelForm):
    """Form used by customers to submit shipping and contact details."""
    # A non-model field for user preference
    save_info = forms.BooleanField(required=False, initial=True, 
                                   label='Save this information for next time (if logged in)')

    class Meta:
        model = Order
        # Fields corresponding to the shipping details in the Order model
        fields = ['full_name', 'email', 'address', 'city', 'zip_code']
        widgets = {
             'full_name': forms.TextInput(attrs={'placeholder': 'Full Name'}),
             'email': forms.EmailInput(attrs={'placeholder': 'Email Address'}),
             'address': forms.TextInput(attrs={'placeholder': 'Street Address'}),
             'city': forms.TextInput(attrs={'placeholder': 'City'}),
             'zip_code': forms.TextInput(attrs={'placeholder': 'Zip/Postal Code'}),
        }