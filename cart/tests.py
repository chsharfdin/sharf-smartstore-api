from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from products.models import Category, Product


class CartAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='buyer', password='TestPass123!')
        self.client.force_authenticate(user=self.user)
        self.category = Category.objects.create(name='Gadgets')
        self.product = Product.objects.create(name='Mouse', category=self.category, description='desc', price=Decimal('19.99'), stock=20)

    def test_add_to_cart(self):
        response = self.client.post('/api/cart/add/', {'product_id': self.product.id, 'quantity': 2})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['total_items'], 2)

    def test_cart_requires_auth(self):
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/cart/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
