import time
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.inventory.models import SKU
from apps.orders.models import Order, OrderLine
from apps.allocation.services import AllocationEngineService

User = get_user_model()

class FCFSAllocationEngineTestCase(TestCase):
    def setUp(self):
        self.operator = User.objects.create_user(email="operator@test.com", password="password123", role="OPERATOR")
        self.customer1 = User.objects.create_user(email="c1@test.com", password="password123", role="CUSTOMER")
        self.customer2 = User.objects.create_user(email="c2@test.com", password="password123", role="CUSTOMER")
        
        self.sku = SKU.objects.create(code="LIMITED_STOCK", name="Rare Item", available_quantity=5)

    def test_first_come_first_served_logic(self):
        order1 = Order.objects.create(customer=self.customer1)
        OrderLine.objects.create(order=order1, sku=self.sku, quantity=4)
        
        time.sleep(0.01)
        
        order2 = Order.objects.create(customer=self.customer2)
        OrderLine.objects.create(order=order2, sku=self.sku, quantity=2)

        AllocationEngineService.run_allocation(actor=self.operator)
        
        order1.refresh_from_db()
        order2.refresh_from_db()
        self.sku.refresh_from_db()

        self.assertEqual(order1.status, 'ALLOCATED')
        self.assertEqual(order2.status, 'BACKORDERED')
        
        self.assertEqual(self.sku.available_quantity, 1)
        self.assertEqual(self.sku.reserved_quantity, 4)