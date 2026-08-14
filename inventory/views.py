from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from .models import Category, Product

# ==================== CATEGORIES ====================

@login_required
def categories_view(request):
    categories = Category.objects.all().order_by('name')
    return render(request, 'inventory/categories.html', {'categories': categories})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        icon = request.POST.get('icon', 'fa-tag')
        
        if Category.objects.filter(name__iexact=name).exists():
            messages.error(request, f'Category "{name}" already exists!')
            return redirect('categories')
        
        category = Category.objects.create(
            name=name,
            description=description,
            icon=icon
        )
        messages.success(request, f'Category "{name}" created successfully!')
        return redirect('categories')
    
    return redirect('categories')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if category.products.exists():
        messages.error(request, f'Cannot delete "{category.name}" - it has products linked to it!')
    else:
        category.delete()
        messages.success(request, f'Category "{category.name}" deleted!')
    return redirect('categories')

# ==================== PRODUCTS ====================

@login_required
def products_view(request):
    search = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    
    products = Product.objects.select_related('category').all()
    
    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(category__name__icontains=search)
        )
    
    if category_id:
        products = products.filter(category_id=category_id)
    
    categories = Category.objects.filter(is_active=True)
    
    return render(request, 'inventory/products.html', {
        'products': products,
        'categories': categories,
        'search': search,
        'selected_category': int(category_id) if category_id else None
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_product(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        category_id = request.POST.get('category')
        buying_price = request.POST.get('buying_price', 0)
        selling_price = request.POST.get('selling_price', 0)
        quantity = request.POST.get('quantity', 0)
        min_stock = request.POST.get('min_stock', 5)
        
        # Validate category exists
        if not Category.objects.filter(id=category_id, is_active=True).exists():
            messages.error(request, 'Please select a valid category!')
            return redirect('add_product')
        
        # Check if product exists
        if Product.objects.filter(name__iexact=name).exists():
            messages.error(request, f'Product "{name}" already exists!')
            return redirect('add_product')
        
        product = Product.objects.create(
            name=name,
            category_id=category_id,
            buying_price=buying_price,
            selling_price=selling_price,
            quantity=quantity,
            min_stock=min_stock
        )
        
        messages.success(request, f'Product "{name}" added successfully!')
        return redirect('products')
    
    categories = Category.objects.filter(is_active=True)
    return render(request, 'inventory/add_product.html', {'categories': categories})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.category_id = request.POST.get('category')
        product.buying_price = request.POST.get('buying_price', 0)
        product.selling_price = request.POST.get('selling_price', 0)
        product.quantity = request.POST.get('quantity', 0)
        product.min_stock = request.POST.get('min_stock', 5)
        product.save()
        
        messages.success(request, f'Product "{product.name}" updated successfully!')
        return redirect('products')
    
    categories = Category.objects.filter(is_active=True)
    return render(request, 'inventory/edit_product.html', {
        'product': product,
        'categories': categories
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product_name = product.name
    product.delete()
    messages.success(request, f'Product "{product_name}" deleted!')
    return redirect('products')
