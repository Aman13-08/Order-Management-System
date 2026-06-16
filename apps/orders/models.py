from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.inventory.models import SKU  

class Order(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Allocation'),
        ('ALLOCATED', 'Stock Reserved'),
        ('FULFILLED', 'Order Dispatched'),
        ('CANCELLED', 'Order Cancelled'),
        ('BACKORDERED', 'Backordered Lack of Stock'),
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.PROTECT,
        related_name='orders'
    )
    order_date = models.DateTimeField(default=timezone.now, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    allocated_at = models.DateTimeField(null=True, blank=True)
    fulfilled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['order_date', 'created_at']

    def __str__(self):
        return f"Order #{self.id} | {self.customer.email} | Status: {self.status}"


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='lines')
    sku = models.ForeignKey(SKU, on_delete=models.PROTECT, related_name='order_lines')
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"Order #{self.order.id} Line | SKU: {self.sku.code} x {self.quantity}"