from django.db import models
from django.core.exceptions import ValidationError
from products.models import Product


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, verbose_name="Produit", on_delete=models.CASCADE, related_name='variants')
    color = models.CharField("Couleur", max_length=60)
    size = models.CharField("Taille", max_length=30)
    sku = models.CharField("SKU", max_length=80, unique=True)
    stock_quantity = models.PositiveIntegerField("Stock disponible", default=0)
    sold_quantity = models.PositiveIntegerField("Quantité vendue", default=0)
    is_active = models.BooleanField("Actif", default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['product', 'color', 'size'], name='unique_product_variant'),
        ]
        indexes = [models.Index(fields=['stock_quantity']), models.Index(fields=['product', 'color', 'size'])]
        ordering = ['product__name', 'color', 'size']

    def save(self, *args, **kwargs):
        self.color = self.color.strip()
        self.size = self.size.strip()
        old_key = None
        if self.pk:
            old = type(self).objects.filter(pk=self.pk).values('sku', 'color', 'size').first()
            if old:
                old_key = (old['color'], old['size'])
        if not self.sku or (old_key and (self.color, self.size) != old_key):
            self.sku = f"{self.product.reference}-{self.color}-{self.size}".upper().replace(' ', '-')
        super().save(*args, **kwargs)

    def clean(self):
        if self.stock_quantity < 0:
            raise ValidationError({'stock_quantity': 'Le stock ne peut pas être négatif.'})

    def __str__(self):
        return f"{self.product.name} - {self.color} - {self.size}"


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        IN = 'IN', 'Entrée'
        OUT = 'OUT', 'Sortie'
        SALE = 'SALE', 'Vente'
        CORRECTION = 'CORRECTION', 'Correction'

    product_variant = models.ForeignKey(ProductVariant, verbose_name="Variante", on_delete=models.PROTECT, related_name='movements')
    movement_type = models.CharField("Type", max_length=12, choices=MovementType.choices)
    quantity = models.PositiveIntegerField("Quantité")
    previous_stock = models.PositiveIntegerField("Ancien stock")
    new_stock = models.PositiveIntegerField("Nouveau stock")
    reason = models.CharField("Motif", max_length=255, blank=True)
    created_at = models.DateTimeField("Créé le", auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['movement_type', 'created_at'])]

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product_variant} - {self.quantity}"
