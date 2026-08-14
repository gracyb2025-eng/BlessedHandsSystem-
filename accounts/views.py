import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Sum
from django.db import connection
from django.apps import apps
from sales.models import Sale
from expenses.models import Expense
from services.models import Service
from inventory.models import Product
from datetime import date

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        
        if is_ajax:
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({'success': False, 'error': 'Invalid request.'}, status=400)
            username = data.get('username')
            password = data.get('password')
        else:
            username = request.POST.get('username')
            password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if is_ajax:
                return JsonResponse({'success': True, 'redirect': '/dashboard/', 'username': user.username})
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            if is_ajax:
                return JsonResponse({'success': False, 'error': 'Invalid username or password.'}, status=400)
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')

def logout_view(request):
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        logout(request)
        if is_ajax:
            return JsonResponse({'success': True, 'redirect': '/login/'})
        messages.success(request, 'You have been logged out.')
        return redirect('login')
    
    return render(request, 'accounts/logout.html')

@login_required
def dashboard(request):
    if not request.user.is_superuser:
        return redirect('record_sale')
    
    today = date.today()
    
    # Get today's sales
    today_sales = Sale.objects.filter(created_at__date=today)
    total_sales_today = today_sales.aggregate(total=Sum('total_amount'))['total'] or 0
    sales_count_today = today_sales.count()
    
    # Get today's expenses
    today_expenses = Expense.objects.filter(date=today)
    total_expenses_today = today_expenses.aggregate(total=Sum('amount'))['total'] or 0
    expenses_count_today = today_expenses.count()
    
    # Get today's services
    today_services = Service.objects.filter(date=today)
    total_services_today = today_services.aggregate(total=Sum('total_amount'))['total'] or 0
    services_count_today = today_services.count()
    
    # Calculate profit
    profit_today = total_sales_today + total_services_today - total_expenses_today
    
    # Get all-time totals
    all_sales = Sale.objects.all()
    total_sales_all = all_sales.aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Get products and categories
    products = Product.objects.all()
    products_count = products.count()
    categories_count = Product.objects.values('category').distinct().count()
    
    # Get low stock items
    low_stock = Product.objects.filter(quantity__lte=5)
    low_stock_count = low_stock.count()
    
    context = {
        # Today's data
        'total_sales': total_sales_today,
        'sales_count': sales_count_today,
        'sales': today_sales,
        'total_expenses': total_expenses_today,
        'expenses_count': expenses_count_today,
        'total_services': total_services_today,
        'services_count': services_count_today,
        'profit': profit_today,
        
        # All-time data
        'total_sales_all': total_sales_all,
        'products_count': products_count,
        'categories_count': categories_count,
        'low_stock_count': low_stock_count,
        'low_stock_items': low_stock,
        
        # Date
        'today': today,
    }
    
    return render(request, 'accounts/dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def register_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        is_staff = request.POST.get('is_staff') == 'on'
        role = request.POST.get('role', 'attendant')
        is_superuser = (role == 'admin')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'accounts/register_user.html', {'users': User.objects.all()})
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'accounts/register_user.html', {'users': User.objects.all()})
        
        if email and User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists!')
            return render(request, 'accounts/register_user.html', {'users': User.objects.all()})
        
        user = User.objects.create_user(username, email, password)
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.save()
        
        messages.success(request, f'User "{username}" created successfully!')
        return redirect('register_user')
    
    return render(request, 'accounts/register_user.html', {'users': User.objects.all()})

@login_required
@user_passes_test(lambda u: u.is_superuser)
def reset_system(request):
    if request.method == 'POST':
        apps_to_clear = ['inventory', 'sales', 'expenses', 'services']
        
        for app_name in apps_to_clear:
            for model in apps.get_app_config(app_name).get_models():
                model.objects.all().delete()
        
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM sqlite_sequence;")
        
        messages.success(request, '✅ All system data has been cleared! The system is now fresh.')
        return redirect('dashboard')
    
    return render(request, 'accounts/reset_system.html')
