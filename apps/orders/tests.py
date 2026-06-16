from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from apps.inventory.models import SKU
from apps.orders.models import Order, OrderLine

User = get_user_model()

class OrderServiceAndPermissionsTestCase(APITestCase):
    def setUp(self):
        self.customer1 = User.objects.create_user(email="cust1@test.com", password="password123", role="CUSTOMER")
        self.customer2 = User.objects.create_user(email="cust2@test.com", password="password123", role="CUSTOMER")
        self.sku = SKU.objects.create(code="ORDER_SKU", name="Order Item", available_quantity=20)
        
        self.login_url = reverse('token_login')
        self.order_url = reverse('order-list')

    def get_auth_token(self, user):
        response = self.client.post(self.login_url, {'email': user.email, 'password': 'password123'}, format='json')
        return f"Bearer {response.data['access']}"

    def test_order_ingestion_endpoint(self):
        token = self.get_auth_token(self.customer1)
        self.client.credentials(HTTP_AUTHORIZATION=token)
        
        payload = {
            "lines": [
                {"sku": self.sku.id, "quantity": 3}
            ]
        }
        response = self.client.post(self.order_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'PENDING')

    def test_owner_permission_isolation_guardrail(self):
        order_cust2 = Order.objects.create(customer=self.customer2)
        detail_url = reverse('order-detail', kwargs={'pk': order_cust2.id})
        
        token = self.get_auth_token(self.customer1)
        self.client.credentials(HTTP_AUTHORIZATION=token)
        
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)