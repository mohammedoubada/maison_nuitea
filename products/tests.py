from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Product


class ProductTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('admin', password='Testpass123!')
        self.client.force_login(self.user)

    def test_product_creation(self):
        response = self.client.post(reverse('product_create'), {
            'name': 'Pyjama Satin',
            'description': 'Collection',
            'purchase_price': '100.00',
            'selling_price': '250.00',
            'is_active': 'on',
        })
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(name='Pyjama Satin')
        self.assertTrue(product.reference)
