# accounts/forms.py (Create this file)

from django import forms
from django.contrib.auth.forms import AuthenticationForm

class CustomAdminLoginForm(AuthenticationForm):
    """
    A placeholder form that inherits from Django's default login form.
    This resolves the ModuleNotFoundError from accounts/views.py.
    You can customize this later if needed.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional: You can add custom styling or fields here
        # Example: self.fields['username'].widget.attrs['placeholder'] = 'Admin Username'