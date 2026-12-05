from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse
from decimal import Decimal
from products.models import Product
from inventory.models import ProductVariant
from sales.models import Sale


class InventoryAndSaleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('admin', password='Testpass123!')
        self.client.force_login(self.user)
        self.product = Product.objects.create(name='Pyjama Satin', purchase_price='100.00', selling_price='250.00')
        self.variant = ProductVariant.objects.create(product=self.product, color='Noir', size='M', stock_quantity=10)

    def test_variant_creation(self):
        self.assertEqual(self.variant.stock_quantity, 10)
        self.assertTrue(self.variant.sku)

    def test_free_text_variant_and_duplicate_prevention(self):
        from products.forms import VariantForm
        form = VariantForm({
            'color': '  Rose poudré  ',
            'size': 'XL',
            'stock_quantity': 12,
            'is_active': 'on',
        }, product=self.product)
        self.assertTrue(form.is_valid(), form.errors)
        variant = form.save()
        self.assertEqual(variant.color, 'Rose poudré')
        duplicate = VariantForm({
            'color': 'rose poudré',
            'size': 'XL',
            'stock_quantity': 5,
            'is_active': 'on',
        }, product=self.product)
        self.assertFalse(duplicate.is_valid())

    def test_variant_edit_updates_free_text_and_sku(self):
        from products.forms import VariantForm
        form = VariantForm({
            'color': 'Beige rosé',
            'size': 'XL',
            'stock_quantity': 12,
            'is_active': 'on',
        }, instance=self.variant, product=self.product)
        self.assertTrue(form.is_valid(), form.errors)
        variant = form.save()
        self.assertEqual(variant.color, 'Beige rosé')
        self.assertEqual(variant.size, 'XL')
        self.assertIn('BEIGE-ROSÉ', variant.sku)

    def test_stock_add(self):
        response = self.client.post(reverse('stock_add'), {'variant': self.variant.pk, 'quantity': 5, 'reason': 'Réassort'})
        self.assertEqual(response.status_code, 302)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 15)

    def test_stock_remove_prevents_negative(self):
        response = self.client.post(reverse('stock_remove'), {'variant': self.variant.pk, 'quantity': 20, 'reason': 'Erreur'})
        self.assertEqual(response.status_code, 200)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 10)

    def test_sale_deducts_stock_and_calculates_total(self):
        response = self.client.post(reverse('sale_create'), {
            'sale_date': timezone.localdate().isoformat(),
            'variant': self.variant.pk,
            'quantity': 3,
            'unit_price': '250.00',
            'customer_name': 'Test',
            'notes': '',
        })
        self.assertEqual(response.status_code, 302)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 7)
        self.assertEqual(self.variant.sold_quantity, 3)
        self.assertEqual(Sale.objects.get().total_amount, Decimal('750.00'))

    def test_sale_prevents_excess_quantity(self):
        response = self.client.post(reverse('sale_create'), {
            'sale_date': timezone.localdate().isoformat(),
            'variant': self.variant.pk,
            'quantity': 11,
            'unit_price': '250.00',
            'customer_name': '',
            'notes': '',
        })
        self.assertEqual(response.status_code, 200)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 10)

    def test_sale_cancellation_restores_stock(self):
        self.client.post(reverse('sale_create'), {
            'sale_date': timezone.localdate().isoformat(),
            'variant': self.variant.pk,
            'quantity': 4,
            'unit_price': '250.00',
            'customer_name': '',
            'notes': '',
        })
        sale = Sale.objects.get()
        response = self.client.post(reverse('sale_cancel', args=[sale.pk]))
        self.assertEqual(response.status_code, 302)
        self.variant.refresh_from_db()
        sale.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 10)
        self.assertEqual(self.variant.sold_quantity, 0)
        self.assertTrue(sale.is_cancelled)
