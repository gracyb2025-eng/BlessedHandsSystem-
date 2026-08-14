from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Count
from datetime import datetime, timedelta
from sales.models import Sale
from expenses.models import Expense
from services.models import Service
from inventory.models import Product

@login_required
@user_passes_test(lambda u: u.is_superuser)
def daily_report(request):
    today = datetime.now().date()
    
    # Today's sales
    today_sales = Sale.objects.filter(created_at__date=today)
    total_sales = today_sales.aggregate(total=Sum('total_amount'))['total'] or 0
    sales_count = today_sales.count()
    
    # Today's expenses
    today_expenses = Expense.objects.filter(date=today)
    total_expenses = today_expenses.aggregate(total=Sum('amount'))['total'] or 0
    expense_count = today_expenses.count()
    
    # Today's services
    today_services = Service.objects.filter(date=today)
    total_services = today_services.aggregate(total=Sum('total_amount'))['total'] or 0
    service_count = today_services.count()
    
    # Profit
    profit = total_sales + total_services - total_expenses
    
    # Top selling product today
    top_product = today_sales.values('product__name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold').first()
    
    context = {
        'total_sales': total_sales,
        'sales_count': sales_count,
        'total_expenses': total_expenses,
        'expense_count': expense_count,
        'total_services': total_services,
        'service_count': service_count,
        'profit': profit,
        'top_product': top_product,
        'date': today,
    }
    return render(request, 'reports/daily_report.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def monthly_report(request):
    today = datetime.now()
    month = today.month
    year = today.year
    
    # Monthly sales
    monthly_sales = Sale.objects.filter(created_at__month=month, created_at__year=year)
    total_sales = monthly_sales.aggregate(total=Sum('total_amount'))['total'] or 0
    sales_count = monthly_sales.count()
    
    # Monthly expenses
    monthly_expenses = Expense.objects.filter(date__month=month, date__year=year)
    total_expenses = monthly_expenses.aggregate(total=Sum('amount'))['total'] or 0
    expense_count = monthly_expenses.count()
    
    # Monthly services
    monthly_services = Service.objects.filter(date__month=month, date__year=year)
    total_services = monthly_services.aggregate(total=Sum('total_amount'))['total'] or 0
    service_count = monthly_services.count()
    
    # Profit
    profit = total_sales + total_services - total_expenses
    
    # Expenses by category
    expenses_by_category = monthly_expenses.values('expense_type').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    # Daily sales trend (last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    daily_trend = Sale.objects.filter(
        created_at__date__gte=thirty_days_ago,
        created_at__date__lte=today
    ).values('created_at__date').annotate(
        daily_total=Sum('total_amount')
    ).order_by('created_at__date')
    
    context = {
        'month': month,
        'year': year,
        'month_name': today.strftime('%B'),
        'total_sales': total_sales,
        'sales_count': sales_count,
        'total_expenses': total_expenses,
        'expense_count': expense_count,
        'total_services': total_services,
        'service_count': service_count,
        'profit': profit,
        'expenses_by_category': expenses_by_category,
        'daily_trend': daily_trend,
    }
    return render(request, 'reports/monthly_report.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def product_performance(request):
    # Top selling products
    top_products = Sale.objects.values('product__name', 'product__category__name').annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('total_amount')
    ).order_by('-total_quantity')[:10]
    
    # Low stock products
    low_stock = Product.objects.filter(quantity__lte=10).order_by('quantity')
    
    # Category performance
    category_performance = Sale.objects.values('product__category__name').annotate(
        total_revenue=Sum('total_amount'),
        total_quantity=Sum('quantity')
    ).order_by('-total_revenue')
    
    context = {
        'top_products': top_products,
        'low_stock': low_stock,
        'category_performance': category_performance,
    }
    return render(request, 'reports/product_performance.html', context)

@login_required
@user_passes_test(lambda u: u.is_superuser)
def service_performance(request):
    # Service revenue by type
    service_revenue = Service.objects.values('service_type').annotate(
        total_revenue=Sum('total_amount'),
        total_count=Count('id')
    ).order_by('-total_revenue')
    
    # Calculate average price for each service type
    for service in service_revenue:
        if service['total_count'] > 0:
            service['avg_price'] = service['total_revenue'] / service['total_count']
        else:
            service['avg_price'] = 0
    
    # Monthly service trend (last 30 days)
    today = datetime.now()
    thirty_days_ago = today - timedelta(days=30)
    service_trend = Service.objects.filter(
        date__gte=thirty_days_ago,
        date__lte=today
    ).values('date').annotate(
        daily_revenue=Sum('total_amount')
    ).order_by('date')
    
    # Top customers (by service count)
    top_customers = Service.objects.values('customer_name').annotate(
        total_spent=Sum('total_amount'),
        total_services=Count('id')
    ).order_by('-total_spent')[:10]
    
    context = {
        'service_revenue': service_revenue,
        'service_trend': service_trend,
        'top_customers': top_customers,
    }
    return render(request, 'reports/service_performance.html', context)
