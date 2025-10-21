from django.contrib import admin
from .models import Product, ShoppingCart, Order, Payment, Review, UserProfile

admin.site.register(Product)
admin.site.register(ShoppingCart)
admin.site.register(Order)
admin.site.register(Payment)
admin.site.register(Review)
admin.site.register(UserProfile)