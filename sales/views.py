from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from inventory.models import Product, Category
from .models import Sale

@login_required
def record_sale(request):
    if request.method == 'POST':
        product_id = request.POST.get('product')
        quantity = int(request.POST.get('quantity', 0))
        unit_price = float(request.POST.get('unit_price', 0))
        payment_method = request.POST.get('payment_method', 'cash')
        note = request.POST.get('note', '')
        
        # Get product
        product = get_object_or_404(Product, id=product_id)
        
        # Check if enough stock
        if quantity > product.quantity:
            messages.error(request, f'Not enough stock! Available: {product.quantity}')
            return redirect('record_sale')
        
        # Calculate total
        total_amount = quantity * unit_price
        
        # Create sale
        sale = Sale.objects.create(
            product=product,
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            payment_method=payment_method,
            note=note,
            user=request.user
        )
        
        # Reduce stock
        product.quantity -= quantity
        product.save()
        
        messages.success(request, f'Sale recorded: {product.name} x {quantity} = UGX {total_amount}')
        return redirect('record_sale')
    
    products = Product.objects.filter(quantity__gt=0).order_by('name')
    categories = Category.objects.filter(is_active=True)
    return render(request, 'sales/record_sale.html', {
        'products': products,
        'categories': categories
    })

@login_required
def sales_history(request):
    # Get filter parameters
    search = request.GET.get('search', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    sales = Sale.objects.select_related('product', 'user').all()
    
    if search:
        sales = sales.filter(
            Q(product__name__icontains=search) |
            Q(note__icontains=search)
        )
    
    if date_from:
        sales = sales.filter(created_at__date__gte=date_from)
    
    if date_to:
        sales = sales.filter(created_at__date__lte=date_to)
    
    # Calculate totals
    total_sales = sales.aggregate(total=Sum('total_amount'))['total'] or 0
    total_items = sales.aggregate(total=Sum('quantity'))['total'] or 0
    
    return render(request, 'sales/sales_history.html', {
        'sales': sales,
        'total_sales': total_sales,
        'total_items': total_items,
        'search': search,
        'date_from': date_from,
        'date_to': date_to
    })

@login_required
def sale_detail(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    return render(request, 'sales/sale_detail.html', {'sale': sale})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_sale(request, sale_id):
    sale = get_object_or_404(Sale, id=sale_id)
    
    # Restore stock
    product = sale.product
    product.quantity += sale.quantity
    product.save()
    
    sale.delete()
    messages.success(request, 'Sale deleted and stock restored!')
    return redirect('sales_history')
