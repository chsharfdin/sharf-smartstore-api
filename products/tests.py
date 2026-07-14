from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, Product


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Test Phone', category=self.category, description='desc', price=Decimal('299.99'), stock=10
        )

    def test_product_list_endpoint(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_product_detail_endpoint(self):
        response = self.client.get(f'/api/products/{self.product.slug}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Test Phone')

    def test_product_search(self):
        response = self.client.get('/api/products/?search=Phone')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
