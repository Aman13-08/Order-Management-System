from rest_framework import serializers
from .models import SKU, InventoryLedger

class SKUSerializer(serializers.ModelSerializer):
    class Meta:
        model = SKU
        fields = ['id', 'code', 'name', 'available_quantity', 'reserved_quantity']


class StockAdjustmentSerializer(serializers.Serializer):
    quantity_delta = serializers.IntegerField(required=True)

    def validate_quantity_delta(self, value):
        if value == 0:
            raise serializers.ValidationError("Adjustment delta zero nahi ho sakta.")
        return value


class InventoryLedgerSerializer(serializers.ModelSerializer):
    sku_code = serializers.CharField(source='sku.code', read_only=True)
    actor_email = serializers.CharField(source='actor.email', read_only=True)

    class Meta:
        model = InventoryLedger
        fields = ['id', 'sku', 'sku_code', 'quantity_delta', 'transaction_type', 'actor_email', 'reference', 'created_at']