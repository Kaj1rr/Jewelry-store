from django.contrib import admin

from django.contrib import admin
from .models import Category, Material, Stone, Product, ProductStone,Cart

admin.site.register(Category)
admin.site.register(Material)
admin.site.register(Stone)
admin.site.register(Product)
admin.site.register(ProductStone)
admin.site.register(Cart)
# Register your models here.
