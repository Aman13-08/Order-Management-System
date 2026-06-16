from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SKUViewSet, InventoryLedgerViewSet

router = DefaultRouter()
router.register(r'skus', SKUViewSet, basename='sku')
router.register(r'inventory/ledger', InventoryLedgerViewSet, basename='ledger')

urlpatterns = [
    path('', include(router.urls)),
]