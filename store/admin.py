from django.contrib import admin
from .models import Category, Product, Comment, Order

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Comment)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'total_price', 'created_at')
    list_filter = ('created_at',) 