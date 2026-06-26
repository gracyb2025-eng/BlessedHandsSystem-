from django.urls import path
from . import views

urlpatterns = [
    path('sales/record/', views.record_sale, name='record_sale'),
    path('sales/history/', views.sales_history, name='sales_history'),
    path('sales/<int:sale_id>/', views.sale_detail, name='sale_detail'),
    path('sales/delete/<int:sale_id>/', views.delete_sale, name='delete_sale'),
]
