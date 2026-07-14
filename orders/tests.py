from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from products.models import Category, Product
from .models import Order


class CheckoutAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='buyer', password='TestPass123!', email='buyer@example.com')
        self.client.force_authenticate(user=self.user)
        self.category = Category.objects.create(name='Home')
        self.product = Product.objects.create(name='Lamp', category=self.category, description='desc', price=Decimal('49.99'), stock=10)

    def test_checkout_creates_order(self):
        self.client.post('/api/cart/add/', {'product_id': self.product.id, 'quantity': 2})
        response = self.client.post('/api/orders/checkout/', {
            'full_name': 'Buyer One', 'email': 'buyer@example.com', 'phone': '12345',
            'address': '123 Street', 'city': 'City', 'state': 'State', 'postal_code': '00000',
            'country': 'Country', 'payment_method': 'cod'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Order.objects.first().status, 'processing')
