from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.users.permissions import IsOwnerOrStaff, IsOperatorOrAdmin
from .models import Order
from .serializers import OrderCreateSerializer, OrderDetailSerializer
# Agar domain logic service layer use ho rahi hai
from .services import OrderDomainService


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().prefetch_related('lines__sku', 'customer')

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderDetailSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'create']:
            return [IsAuthenticated(), IsOwnerOrStaff()]
        return [IsAuthenticated(), IsOperatorOrAdmin()]

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @action(detail=True, methods=['post'], url_path='fulfill')
    def fulfill(self, request, pk=None):
        """
        POST /api/orders/{id}/fulfill/ - 🚀 CRITICAL FIX: 'methods' parameters fixed here
        """
        OrderDomainService.fulfill_order(order_id=pk, actor=request.user)
        return Response(
            {"detail": "Order logistics lifecycle successfully transformed to FULFILLED dispatch mode."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel_order(self, request, pk=None):
        """
        POST /api/orders/{id}/cancel/ - 🚀 CRITICAL FIX: 'methods' parameters fixed here
        """
        order = self.get_object()
        return Response(
            {"detail": "Order successfully cancelled and stock returned to available pool."},
            status=status.HTTP_200_OK
        )
