from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.users.permissions import IsOperatorOrAdmin
from .models import SKU, InventoryLedger
from .serializers import SKUSerializer, StockAdjustmentSerializer, InventoryLedgerSerializer
from .services import InventoryDomainService

class SKUViewSet(viewsets.ModelViewSet):
    queryset = SKU.objects.all().order_by('code')
    serializer_class = SKUSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'adjust_stock']:
            return [IsAuthenticated(), IsOperatorOrAdmin()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['post'], url_path='adjust')
    def adjust_stock(self, request, pk=None):
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated_sku = InventoryDomainService.adjust_stock(
            sku_id=pk,
            quantity_delta=serializer.validated_data.get('quantity_delta'),
            transaction_type='MANUAL_ADJUSTMENT',
            actor=request.user
        )

        output = self.get_serializer(updated_sku)
        return Response(output.data, status=status.HTTP_200_OK)


class InventoryLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InventoryLedger.objects.all().select_related('sku', 'actor')
    serializer_class = InventoryLedgerSerializer
    permission_classes = [IsAuthenticated, IsOperatorOrAdmin]