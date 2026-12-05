from django.db import models

# Create your models here.
import uuid
from django.db import models
from django.core.validators import MinValueValidator
from django.utils.text import slugify


class Product(models.Model):
    name = models.CharField("Nom", max_length=160)
    reference = models.CharField("Référence", max_length=30, unique=True, editable=False)
    image = models.ImageField("Image", upload_to='products/', blank=True, null=True)
    description = models.TextField("Description", blank=True)
    purchase_price = models.DecimalField("Prix d'achat", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    selling_price = models.DecimalField("Prix de vente", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    is_active = models.BooleanField("Actif", default=True)
    created_at = models.DateTimeField("Créé le", auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.reference:
            prefix = slugify(self.name).upper()[:8].replace('-', '') or 'PROD'
            self.reference = f"{prefix}-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
