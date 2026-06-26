from django.db import models
from django.contrib.auth.models import User

class Service(models.Model):
    SERVICE_TYPES = [
        ('typesetting', 'Typesetting (Computer/Image)'),
        ('printing', 'Printing'),
        ('photocopy', 'Photocopy'),
        ('laminating', 'Laminating'),
        ('binding', 'Binding'),
        ('design', 'Design'),
    ]
    
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES)
    customer_name = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_service_type_display()} - {self.customer_name} - {self.total_amount}"

    class Meta:
        ordering = ['-date', '-created_at']
