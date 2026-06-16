from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import SKU, InventoryLedger

class InventoryDomainService:

    @classmethod
    @transaction.atomic
    def adjust_stock(cls, sku_id, quantity_delta, transaction_type, actor, reference=None):
        """
        Pessimistic row locking mechanism for warehouse inventory increments/decrements.
        """
        try:
            sku = SKU.objects.select_for_update().get(id=sku_id)
        except SKU.DoesNotExist:
            raise ValidationError("Target SKU inventory pipeline mein nahi mila!")

        new_available = sku.available_quantity + quantity_delta
        if new_available < 0:
            raise ValidationError(f"Stock deficit: Available stock negative ({new_available}) nahi ho sakta.")

        sku.available_quantity = new_available
        sku.save()

        # Build ledger record
        InventoryLedger.objects.create(
            sku=sku,
            quantity_delta=quantity_delta,
            transaction_type=transaction_type,
            actor=actor,
            reference=reference
        )
        return sku

    @classmethod
    @transaction.atomic
    def reverse_stock_allocation(cls, sku_id, quantity, actor, reference=None):
        """
        Safely returns allocated stock from a cancelled order back to the available pool.
        """
        try:
            sku = SKU.objects.select_for_update().get(id=sku_id)
        except SKU.DoesNotExist:
            raise ValidationError("Target SKU reference trace nahi ho paya.")

        if sku.reserved_quantity < quantity:
            raise ValidationError(f"Data integrity failure: Release quantity ({quantity}) exceeds reserved quantity ({sku.reserved_quantity}).")

        sku.reserved_quantity -= quantity
        sku.available_quantity += quantity
        sku.save()

        InventoryLedger.objects.create(
            sku=sku,
            quantity_delta=quantity,
            transaction_type='REVERSAL',
            actor=actor,
            reference=reference
        )
        return sku