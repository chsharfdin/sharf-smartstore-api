from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Profile


class AuthAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_endpoint(self):
        response = self.client.post('/api/auth/register/', {
            'username': 'janedoe', 'email': 'jane@example.com',
            'first_name': 'Jane', 'last_name': 'Doe',
            'password': 'ComplexPass123!', 'password2': 'ComplexPass123!'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='janedoe').exists())

    def test_login_returns_jwt_tokens(self):
        User.objects.create_user(username='buyer', password='TestPass123!')
        response = self.client.post('/api/auth/login/', {'username': 'buyer', 'password': 'TestPass123!'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_profile_created_on_registration(self):
        self.client.post('/api/auth/register/', {
            'username': 'newuser', 'email': 'new@example.com',
            'first_name': 'New', 'last_name': 'User',
            'password': 'ComplexPass123!', 'password2': 'ComplexPass123!'
        })
        self.assertTrue(Profile.objects.filter(user__username='newuser').exists())
