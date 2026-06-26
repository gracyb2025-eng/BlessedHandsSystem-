from django.urls import path
from . import views

urlpatterns = [
    path('expenses/add/', views.add_expense, name='add_expense'),
    path('expenses/view/', views.view_expenses, name='view_expenses'),
    path('expenses/delete/<int:expense_id>/', views.delete_expense, name='delete_expense'),
]
