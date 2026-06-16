from rest_framework import serializers
from apps.inventory.models import SKU
from .models import Order, OrderLine

class OrderLineSerializer(serializers.ModelSerializer):
    sku_code = serializers.CharField(source='sku.code', read_only=True)

    class Meta:
        model = OrderLine
        fields = ['id', 'sku', 'sku_code', 'quantity']


class OrderCreateSerializer(serializers.Serializer):
    order_date = serializers.DateTimeField(required=False, allow_null=True)
    status = serializers.CharField(read_only=True, default='PENDING')
    lines = OrderLineSerializer(many=True, required=True)

    def validate_lines(self, value):
        if not value or len(value) == 0:
            raise serializers.ValidationError("Order must have at least one line item.")
        return value

    def create(self, validated_data):
        lines_data = validated_data.pop('lines')
        order = Order.objects.create(**validated_data)
        
        for line_data in lines_data:
            OrderLine.objects.create(order=order, **line_data)
            
        return order

    def to_representation(self, instance):
        """
        Output serialization overrides object map parameters context formatting safely
        """
        return {
            "id": instance.id,
            "status": instance.status,
            "lines": OrderLineSerializer(instance.lines.all(), many=True).data
        }


class OrderDetailSerializer(serializers.ModelSerializer):
    customer_email = serializers.CharField(source='customer.email', read_only=True)
    lines = OrderLineSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_email', 'order_date', 
            'status', 'lines', 'created_at', 'allocated_at', 'fulfilled_at'
        ]
        read_only_fields = ['id', 'customer', 'status', 'created_at', 'allocated_at', 'fulfilled_at']