from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Q
from datetime import datetime, timedelta
from .models import Expense

@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_expense(request):
    if request.method == 'POST':
        expense_type = request.POST.get('expense_type')
        amount = request.POST.get('amount')
        description = request.POST.get('description', '')
        
        expense = Expense.objects.create(
            expense_type=expense_type,
            amount=amount,
            description=description,
            user=request.user
        )
        
        messages.success(request, f'Expense of UGX {amount} recorded!')
        return redirect('add_expense')
    
    return render(request, 'expenses/add_expense.html')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def view_expenses(request):
    # Get filter parameters
    expense_type = request.GET.get('type', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    search = request.GET.get('search', '')
    
    expenses = Expense.objects.select_related('user').all()
    
    if expense_type:
        expenses = expenses.filter(expense_type=expense_type)
    
    if date_from:
        expenses = expenses.filter(date__gte=date_from)
    
    if date_to:
        expenses = expenses.filter(date__lte=date_to)
    
    if search:
        expenses = expenses.filter(
            Q(description__icontains=search) |
            Q(expense_type__icontains=search)
        )
    
    # Calculate totals
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or 0
    
    # Get expense types for filter
    expense_types = Expense.EXPENSE_TYPES
    
    # Get monthly summary
    current_month = datetime.now().month
    current_year = datetime.now().year
    monthly_expenses = Expense.objects.filter(
        date__month=current_month,
        date__year=current_year
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    return render(request, 'expenses/view_expenses.html', {
        'expenses': expenses,
        'total_expenses': total_expenses,
        'monthly_expenses': monthly_expenses,
        'expense_types': expense_types,
        'selected_type': expense_type,
        'date_from': date_from,
        'date_to': date_to,
        'search': search
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)
    expense.delete()
    messages.success(request, 'Expense deleted!')
    return redirect('view_expenses')
