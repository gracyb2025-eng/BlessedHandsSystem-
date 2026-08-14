from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum, Q
from datetime import datetime
from .models import Service

@login_required
@user_passes_test(lambda u: u.is_superuser)
def record_service(request):
    if request.method == 'POST':
        service_type = request.POST.get('service_type')
        customer_name = request.POST.get('customer_name', '')
        description = request.POST.get('description', '')
        quantity = int(request.POST.get('quantity', 1))
        unit_price = float(request.POST.get('unit_price', 0))
        total_amount = quantity * unit_price
        
        service = Service.objects.create(
            service_type=service_type,
            customer_name=customer_name,
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            user=request.user
        )
        
        messages.success(request, f'Service recorded: {service.get_service_type_display()} - UGX {total_amount}')
        return redirect('record_service')
    
    return render(request, 'services/record_service.html')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def view_services(request):
    service_type = request.GET.get('type', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    search = request.GET.get('search', '')
    
    services = Service.objects.select_related('user').all()
    
    if service_type:
        services = services.filter(service_type=service_type)
    
    if date_from:
        services = services.filter(date__gte=date_from)
    
    if date_to:
        services = services.filter(date__lte=date_to)
    
    if search:
        services = services.filter(
            Q(customer_name__icontains=search) |
            Q(description__icontains=search)
        )
    
    total_revenue = services.aggregate(total=Sum('total_amount'))['total'] or 0
    service_types = Service.SERVICE_TYPES
    
    current_month = datetime.now().month
    current_year = datetime.now().year
    monthly_revenue = Service.objects.filter(
        date__month=current_month,
        date__year=current_year
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    return render(request, 'services/view_services.html', {
        'services': services,
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'service_types': service_types,
        'selected_type': service_type,
        'date_from': date_from,
        'date_to': date_to,
        'search': search
    })

@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    service.delete()
    messages.success(request, 'Service record deleted!')
    return redirect('view_services')
