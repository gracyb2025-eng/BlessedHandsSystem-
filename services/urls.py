from django.urls import path
from . import views

urlpatterns = [
    path('services/record/', views.record_service, name='record_service'),
    path('services/view/', views.view_services, name='view_services'),
    path('services/delete/<int:service_id>/', views.delete_service, name='delete_service'),
]
