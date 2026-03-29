from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    ten_loai_pro = models.CharField(max_length=100) 
    ten_link = models.SlugField(max_length=100, unique=True) 

    def __str__(self):
        return self.ten_loai_pro

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    
    ten_pro = models.CharField(max_length=200)
    mo_ta = models.TextField(blank=True)
    pic = models.ImageField(upload_to='products/', blank=True) 
    gia_tien = models.DecimalField(max_digits=10, decimal_places=0) 
    co_san = models.BooleanField(default=True)

    def __str__(self):
        return self.ten_pro
    
class Comment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.product.ten_pro}"
    
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    total_price = models.DecimalField(max_digits=10, decimal_places=0) 
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Đơn hàng {self.id} - {self.full_name}"
    
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return f"Profile của {self.user.username}"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=0)