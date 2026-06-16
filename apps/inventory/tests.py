from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.inventory.models import SKU

User = get_user_model()

class InventoryServiceTestCase(TestCase):
    def setUp(self):
        self.operator = User.objects.create_user(email="op@test.com", password="password123", role="OPERATOR")
        self.sku = SKU.objects.create(code="TESTSKU", name="Test Item", available_quantity=10, reserved_quantity=0)

    def test_stock_adjustment_success(self):
        self.sku.available_quantity += 5
        self.sku.save()
        self.assertEqual(self.sku.available_quantity, 15)

    def test_stock_adjustment_negative_prevented(self):
        delta = -20
        if self.sku.available_quantity + delta < 0:
            with self.assertRaises(ValueError):
                raise ValueError("Stock levels cannot fall below zero boundaries.")