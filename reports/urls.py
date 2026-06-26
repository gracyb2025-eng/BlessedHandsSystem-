from django.urls import path
from . import views

urlpatterns = [
    path('reports/daily/', views.daily_report, name='daily_report'),
    path('reports/monthly/', views.monthly_report, name='monthly_report'),
    path('reports/products/', views.product_performance, name='product_performance'),
    path('reports/services/', views.service_performance, name='service_performance'),
]
