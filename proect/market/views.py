from django.shortcuts import render, redirect 
from django.contrib.auth.decorators import login_required
from .models import Product, Category, Material, Cart

def home(request):
    products = Product.objects.filter(in_stock=True)[:6]
    return render(request, 'index.html', {
        'products': products,
        'page_title': 'Новые поступления'
    })

def all_products(request):
    products = Product.objects.all()
    return render(request, 'index.html', {
        'products': products,
        'page_title': 'Все товары'
    })

def product_detail(request, product_id):
    product = Product.objects.get(id=product_id)
    return render(request, 'product_detail.html', {'product': product})

def category_page(request, category_name):
    category = Category.objects.get(name=category_name)
    products = category.products.filter(in_stock=True)
    return render(request, 'index.html', {
        'products': products,
        'page_title': category.name
    })

def material_page(request, material_name):
    material = Material.objects.get(name=material_name)
    products = material.products.filter(in_stock=True)
    return render(request, 'index.html', {
        'products': products,
        'page_title': material.name + ' украшения'
    })

def expensive_products(request):
    products = [p for p in Product.objects.filter(in_stock=True) if p.is_expensive()]
    return render(request, 'index.html', {
        'products': products,
        'page_title': 'Дорогие украшения'
    })

def cheap_products(request):
    products = Product.objects.filter(in_stock=True, price__lt=30000)
    return render(request, 'index.html', {
        'products': products,
        'page_title': 'Украшения до 30,000 руб'
    })


@login_required
def cart_view(request):
    items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in items)
    
    return render(request, 'cart.html', {
        'items': items,
        'total': total
    })

@login_required
def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    return redirect('cart')

@login_required
def increase_quantity(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id, user=request.user)
    cart_item.quantity += 1
    cart_item.save()
    return redirect('cart')

@login_required
def decrease_quantity(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id, user=request.user)
    
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()  
    
    return redirect('cart')

@login_required
def remove_from_cart(request, cart_id):
    Cart.objects.filter(id=cart_id, user=request.user).delete()
    return redirect('cart')
