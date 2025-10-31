# accounts/views.py - Final Consolidated Version

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# NOTE: We keep this import even if CustomAdminLoginForm inherits from AuthenticationForm, 
# as it was defined in forms.py to satisfy prior dependencies.

# --- 1. Customer Authentication Views (Standard Users) ---

def user_login(request):
    """Handles regular customer login."""
    if request.user.is_authenticated:
        # If already logged in, redirect to home
        return redirect('home')

    if request.method == 'POST':
        # Use Django's built-in AuthenticationForm
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                
                # Handle redirection to the page user was trying to access
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                else:
                    return redirect('home') # Default redirect
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_signup(request):
    """Handles customer registration."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Automatically log the user in after registration
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome to the Music Store.')
            return redirect('home')
        else:
            # Add error messages if the form is invalid
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in {field}: {error}")
    else:
        form = UserCreationForm()
        
    return render(request, 'accounts/signup.html', {'form': form})


def user_logout(request):
    """Logs the user out and redirects to home."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# --- 2. Custom Admin View ---

def admin_login(request):
    """Handles login specifically for admin/staff users."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            # Already logged in as staff
            return redirect('admin_dashboard')
        else:
            # Regular user trying to access admin login
            messages.warning(request, "You are already logged in as a customer.")
            return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None and user.is_active and user.is_staff:
                # Success: User is active and is staff
                login(request, user)
                messages.success(request, f"Welcome, Admin {username}!")
                return redirect('admin_dashboard')
            else:
                # Failure: Invalid credentials OR user is not staff
                messages.error(request, "Access denied. Invalid credentials or user is not authorized for admin access.")
    else:
        form = AuthenticationForm()

    # Renders the custom admin login template
    return render(request, 'accounts/admin_login.html', {'form': form})