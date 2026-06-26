from django.db import models
from django.contrib.auth.models import User

class Expense(models.Model):
    EXPENSE_TYPES = [
        ('stock', 'Stock Purchase'),
        ('rent', 'Rent'),
        ('transport', 'Transport'),
        ('utilities', 'Utilities (Electricity, Water)'),
        ('salary', 'Salary'),
        ('repairs', 'Repairs & Maintenance'),
        ('marketing', 'Marketing & Advertising'),
        ('other', 'Other'),
    ]
    
    expense_type = models.CharField(max_length=20, choices=EXPENSE_TYPES, default='other')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    date = models.DateField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_expense_type_display()} - {self.amount} - {self.date}"

    class Meta:
        ordering = ['-date', '-created_at']
