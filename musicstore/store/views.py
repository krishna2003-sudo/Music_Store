# store/views.py - FINAL CONSOLIDATED VERSION

# --- 1. Imports ---
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.db.models import Q # Needed for search functionality
from django.contrib.auth.models import User # For linking Orders

# Import models and forms from the local app directory
from .models import Product, Category, Order, OrderItem
from .forms import ProductForm, CategoryForm, OrderStatusForm, CheckoutForm # Added CheckoutForm

# --- 2. Helper Functions ---

def is_admin(user):
    """Checks if the user is active staff (for custom admin access)."""
    return user.is_active and user.is_staff

def get_cart_data(request):
    """Retrieves cart data from session, calculates totals, and returns context."""
    cart = request.session.get('cart', {})
    
    cart_items = []
    total_price = 0
    total_quantity = 0

    # Fetch all products in the cart in one query
    product_ids = [int(key) for key in cart.keys()]
    products = Product.objects.filter(pk__in=product_ids) 
    product_map = {product.id: product for product in products}
    
    for product_id, item_data in cart.items():
        product_obj = product_map.get(int(product_id))
        if not product_obj:
            continue # Skip if product no longer exists
            
        item_quantity = item_data.get('quantity', 0)
        item_price = product_obj.price 
        
        subtotal = item_price * item_quantity
        total_price += subtotal
        total_quantity += item_quantity

        cart_items.append({
            'product': product_obj,
            'quantity': item_quantity,
            'subtotal': subtotal,
        })

    return {'cart_items': cart_items, 'total_price': total_price, 'total_quantity': total_quantity}


# ----------------------------------------------------------------------
# --- 3. Frontend Store Views (Home, Shop, Cart) ---
# ----------------------------------------------------------------------

def home(request):
    """Home Page - displays featured items and categories."""
    featured_products = Product.objects.filter(is_available=True).order_by('-created_at')[:4]
    categories = Category.objects.all()
    
    context = {
        'title': 'The Best Instruments Online',
        'featured_products': featured_products,
        'categories': categories,
    }
    return render(request, 'store/home.html', context)


def product_list(request, category_slug=None):
    """Product Listing Page - shows all instruments with optional filter/search."""
    
    products = Product.objects.filter(is_available=True, stock__gt=0).order_by('name')
    categories = Category.objects.all()
    current_category = None
    
    # Category Filtering
    if category_slug:
        current_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=current_category)

    # Search Functionality
    search_query = request.GET.get('q')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
        
    context = {
        'products': products,
        'categories': categories,
        'current_category': current_category,
        'search_query': search_query,
        'title': current_category.name if current_category else 'All Instruments',
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, pk):
    """Product Detail Page - shows instrument details."""
    product = get_object_or_404(Product, pk=pk, is_available=True)
    
    context = {
        'product': product,
        'title': product.name,
    }
    return render(request, 'store/product_detail.html', context)


def add_to_cart(request, pk):
    """Adds a product to the cart or updates its quantity."""
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk, is_available=True)
        
        try:
            quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            quantity = 1

        cart = request.session.get('cart', {})
        product_id_str = str(product.id)

        # Calculate new quantity
        current_q = cart.get(product_id_str, {}).get('quantity', 0)
        new_q = current_q + quantity

        # Prevent adding more than available stock (simple check)
        if new_q > product.stock:
             new_q = product.stock
             messages.error(request, f"Limited to {product.stock} units of {product.name}.")

        if new_q > 0:
            cart[product_id_str] = {
                'price': str(product.price), # Store price as string
                'quantity': new_q
            }
        
        request.session['cart'] = cart
        request.session.modified = True
        
        if quantity > 0: # Only show success if they successfully added some quantity
            messages.success(request, f"{quantity} x {product.name} added to cart!")
        return redirect('product_detail', pk=pk)
    
    return redirect('home')


def cart_view(request):
    """Displays the cart contents, allows quantity update and item removal."""
    cart_context = get_cart_data(request)
    return render(request, 'store/cart.html', cart_context)


def remove_from_cart(request, pk):
    """Removes a product entirely from the cart."""
    product_id_str = str(pk)
    cart = request.session.get('cart', {})
    
    if product_id_str in cart:
        del cart[product_id_str]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, "Item removed from cart.")
    
    return redirect('cart_view')


def update_cart_quantity(request, pk):
    """Updates the quantity of an item in the cart."""
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        product_id_str = str(product.id)
        
        try:
            new_quantity = int(request.POST.get('quantity'))
        except ValueError:
            return redirect('cart_view')

        cart = request.session.get('cart', {})
        
        if product_id_str in cart:
            if new_quantity <= 0:
                del cart[product_id_str]
                messages.info(request, f"{product.name} removed from cart.")
            elif new_quantity > product.stock:
                 cart[product_id_str]['quantity'] = product.stock
                 messages.error(request, f"Limited to maximum available stock of {product.stock} for {product.name}.")
            else:
                cart[product_id_str]['quantity'] = new_quantity
                messages.success(request, f"Quantity for {product.name} updated.")

            request.session['cart'] = cart
            request.session.modified = True
        
    return redirect('cart_view')

# --- Checkout Views (Added in Step 17) ---

def checkout(request):
    """Collects user details and processes the final order."""
    cart_context = get_cart_data(request)
    cart_items = cart_context['cart_items']
    
    if not cart_items:
        messages.error(request, "Your cart is empty. Please add items before checking out.")
        return redirect('cart_view')
    
    initial_data = {}
    if request.user.is_authenticated:
        initial_data['email'] = request.user.email
        initial_data['full_name'] = request.user.get_full_name() or request.user.username
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            
            if request.user.is_authenticated:
                order.customer = request.user
            
            order.paid = True 
            order.save()
            
            # Create OrderItem instances and update product stock
            for item in cart_items:
                product = item['product']
                
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=item['product'].price,
                    quantity=item['quantity']
                )
                
                # Update Stock (Crucial step!)
                product.stock -= item['quantity']
                product.save()

            # Clear the session cart
            request.session['cart'] = {}
            request.session.modified = True
            
            messages.success(request, f"Order #{order.id} placed successfully! Thank you for your purchase.")
            return redirect('order_complete')

    else:
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_context': cart_context,
        'total_price': cart_context['total_price'],
    }
    return render(request, 'store/checkout.html', context)


def order_complete(request):
    """Simple confirmation page after checkout."""
    return render(request, 'store/order_complete.html', {'title': 'Order Placed'})


# ----------------------------------------------------------------------
# --- 4. Custom Admin Dashboard Views (Unchanged) ---
# ----------------------------------------------------------------------

@user_passes_test(is_admin)
def admin_dashboard(request):
    """Main dashboard overview page."""
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    recent_orders = Order.objects.order_by('-created_at')[:5]

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'recent_orders': recent_orders,
    }
    return render(request, 'store/admin/dashboard.html', context)

# --- 4.1. Product Management (CRUD) ---
# ... (admin_product_list, admin_product_create, admin_product_update, admin_product_delete functions) ...

@user_passes_test(is_admin)
def admin_product_list(request):
    """List all products."""
    products = Product.objects.all().order_by('name')
    return render(request, 'store/admin/product_list.html', {'products': products})

@user_passes_test(is_admin)
def admin_product_create(request):
    """Add a new product."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product created successfully!')
            return redirect('admin_product_list')
    else:
        form = ProductForm()
        
    return render(request, 'store/admin/product_form.html', {'form': form, 'title': 'Add New Instrument'})

@user_passes_test(is_admin)
def admin_product_update(request, pk):
    """Edit an existing product."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('admin_product_list')
    else:
        form = ProductForm(instance=product)
        
    return render(request, 'store/admin/product_form.html', {'form': form, 'title': f'Edit Instrument: {product.name}'})

@user_passes_test(is_admin)
def admin_product_delete(request, pk):
    """Delete a product."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, f'Product "{product.name}" deleted.')
        return redirect('admin_product_list')
    
    return render(request, 'store/admin/product_confirm_delete.html', {'product': product})


# --- 4.2. Category Management (CRUD) ---

@user_passes_test(is_admin)
def admin_category_list(request):
    """List all categories."""
    categories = Category.objects.all().order_by('name')
    return render(request, 'store/admin/category_list.html', {'categories': categories})

@user_passes_test(is_admin)
def admin_category_create(request):
    """Add a new category."""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully!')
            return redirect('admin_category_list')
    else:
        form = CategoryForm()

    return render(request, 'store/admin/category_form.html', {'form': form, 'title': 'Add New Category'})

@user_passes_test(is_admin)
def admin_category_update(request, pk):
    """Edit an existing category."""
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category.name}" updated successfully!')
            return redirect('admin_category_list')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'store/admin/category_form.html', {'form': form, 'title': f'Edit Category: {category.name}'})

@user_passes_test(is_admin)
def admin_category_delete(request, pk):
    """Delete a category."""
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        if category.products.exists():
            messages.error(request, f'Cannot delete category "{category.name}". Please delete all associated products first.')
            return redirect('admin_category_list')

        category.delete()
        messages.success(request, f'Category "{category.name}" deleted.')
        return redirect('admin_category_list')

    return render(request, 'store/admin/category_confirm_delete.html', {'category': category})

# --- 4.3. Order Management ---

@user_passes_test(is_admin)
def admin_order_list(request):
    """List all orders, sorted by newest first."""
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'store/admin/order_list.html', {'orders': orders})

@user_passes_test(is_admin)
def admin_order_detail(request, pk):
    """View the details of a single order and update its status."""
    order = get_object_or_404(Order, pk=pk)
    order_items = order.items.all()
    
    # Handle status update form
    if request.method == 'POST':
        form = OrderStatusForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Order {order.id} status updated to "{order.status}"!')
            return redirect('admin_order_detail', pk=order.id)
    else:
        form = OrderStatusForm(instance=order)

    context = {
        'order': order,
        'order_items': order_items,
        'form': form,
    }
    return render(request, 'store/admin/order_detail.html', context)

@user_passes_test(is_admin)
def admin_order_delete(request, pk):
    """Delete an order (for cleanup only)."""
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.delete()
        messages.success(request, f'Order {order.id} deleted successfully.')
        return redirect('admin_order_list')
    
    return render(request, 'store/admin/order_confirm_delete.html', {'order': order})