from django.db import models
from django.conf import settings

class SKU(models.Model):
    code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    available_quantity = models.IntegerField(default=0)
    reserved_quantity = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.code} [Avail: {self.available_quantity} | Res: {self.reserved_quantity}]"


class InventoryLedger(models.Model):
    TRANSACTION_TYPES = (
        ('MANUAL_ADJUSTMENT', 'Manual Adjustment by Staff'),
        ('ALLOCATION', 'Allocated to Order'),
        ('REVERSAL', 'Allocation Reversed'),
        ('FULFILLMENT', 'Dispatched Fulfillment'),
    )

    sku = models.ForeignKey(SKU, on_delete=models.CASCADE, related_name='ledger_entries')
    quantity_delta = models.IntegerField()
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPES)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    reference = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sku.code} | Delta: {self.quantity_delta} | Type: {self.transaction_type}"