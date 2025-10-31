# store/models.py

from django.db import models
from django.contrib.auth.models import User # Using Django's default User for customer linking

# --- Product Management Models ---

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True) # For clean, SEO-friendly URLs

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ('name',)

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    
    # Inventory and Status
    stock = models.IntegerField(default=0)
    is_available = models.BooleanField(default=True)
    
    # Time stamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

# --- Order/Cart Models ---

class Order(models.Model):
    # Link to the user who placed the order (Optional: NULL for guest checkouts)
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Delivery Details (Collected on Checkout Page)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.CharField(max_length=250)
    city = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=10)

    # Order Details
    created_at = models.DateTimeField(auto_now_add=True)
    paid = models.BooleanField(default=False)
    
    # Status field for Admin Dashboard
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending') 

    class Meta:
        ordering = ('-created_at',)

    def get_total_cost(self):
        # Calculates the total cost from related order items
        return sum(item.get_cost() for item in self.items.all()) 

    def __str__(self):
        return f'Order {self.id}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    # Store price at time of order in case product price changes later
    price = models.DecimalField(max_digits=10, decimal_places=2) 
    quantity = models.PositiveIntegerField(default=1)

    def get_cost(self):
        return self.price * self.quantity

    def __str__(self):
        return str(self.id)