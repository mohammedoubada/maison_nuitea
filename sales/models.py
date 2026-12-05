from django.db import models

# Create your models here.
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from inventory.models import ProductVariant


class Sale(models.Model):
    reference = models.CharField("Référence", max_length=30, unique=True, editable=False)
    sale_date = models.DateField("Date de vente")
    customer_name = models.CharField("Client", max_length=160, blank=True)
    notes = models.TextField("Notes", blank=True)
    total_amount = models.DecimalField("Montant total", max_digits=14, decimal_places=2, default=0)
    created_at = models.DateTimeField("Créé le", auto_now_add=True)
    is_cancelled = models.BooleanField("Annulée", default=False)

    class Meta:
        ordering = ['-sale_date', '-created_at']
        indexes = [models.Index(fields=['sale_date']), models.Index(fields=['is_cancelled'])]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"VENT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.reference


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, verbose_name="Vente", on_delete=models.CASCADE, related_name='items')
    product_variant = models.ForeignKey(ProductVariant, verbose_name="Variante", on_delete=models.PROTECT, related_name='sale_items')
    quantity = models.PositiveIntegerField("Quantité", validators=[MinValueValidator(1)])
    unit_price = models.DecimalField("Prix unitaire", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    purchase_price_snapshot = models.DecimalField("Prix d'achat", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    total_amount = models.DecimalField("Montant", max_digits=14, decimal_places=2, default=0)

    class Meta:
        indexes = [models.Index(fields=['sale', 'product_variant'])]

    def save(self, *args, **kwargs):
        self.total_amount = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.sale.reference} - {self.product_variant}"
