from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    def product_count(self):
        return self.products.count()
    
    def has_products(self):
        return self.products.exists()

class Material(models.Model):
    name = models.CharField(max_length=50)
    fineness = models.IntegerField()
    color = models.CharField(max_length=30)
    
    def __str__(self):
        return f"{self.name} {self.fineness}"
    
    def get_products_in_stock(self):
        return self.products.filter(in_stock=True)
    
    def average_price(self):
        from django.db.models import Avg
        avg = self.products.aggregate(Avg('price'))
        return avg['price__avg'] if avg['price__avg'] else 0

class Stone(models.Model):
    name = models.CharField(max_length=50)
    stone_type = models.CharField(max_length=30)
    color = models.CharField(max_length=30, blank=True)
    
    def __str__(self):
        return self.name
    
    def used_in_products(self):
        return self.productstone_set.count()
    
    def get_products_with_this_stone(self):
        return Product.objects.filter(productstone__stone=self).distinct()

class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='products')
    
    weight = models.FloatField()
    size = models.CharField(max_length=20, blank=True)
    
    price = models.FloatField()
    discount = models.IntegerField(default=0)
    in_stock = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    def final_price(self):
        if self.discount > 0:
            return self.price * (100 - self.discount) / 100
        return self.price
    
    def get_stones(self):
        stones = []
        for ps in self.productstone_set.all():
            stones.append(f"{ps.stone.name} x{ps.quantity}")
        return ", ".join(stones) if stones else "Без камней"
    
    def is_expensive(self):
        return self.price > 50000
    
    def can_add_to_cart(self):
        return self.in_stock and self.price > 0

class ProductStone(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    stone = models.ForeignKey(Stone, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    
    class Meta:
        unique_together = ['product', 'stone']
    
    def __str__(self):
        return f"{self.stone.name} в {self.product.name}"
    
    def total_stone_weight(self):
        return self.quantity * 0.2
    
    def is_main_stone(self):
        return self.quantity >= 1
    
class Cart(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default = 1)
    
    def __str__(self):
        return f"{self.user.username}: {self.product.name} x {self.quantity}"
    
    def total_price(self):
        return self.product.final_price() * self.quantity
    
    