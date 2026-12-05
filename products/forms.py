from django import forms
from .models import Product
from inventory.models import ProductVariant


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'image', 'description', 'purchase_price', 'selling_price', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
        }


class VariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariant
        fields = ['color', 'size', 'stock_quantity', 'is_active']
        widgets = {
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex. Rose poudré'}),
            'size': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex. XL'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def __init__(self, *args, product=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.product = product

    def clean(self):
        cleaned = super().clean()
        color = cleaned.get('color', '').strip()
        size = cleaned.get('size', '').strip()
        if not color:
            self.add_error('color', 'Veuillez saisir une couleur.')
        if not size:
            self.add_error('size', 'Veuillez saisir une taille.')
        if color and size and self.product:
            duplicate = ProductVariant.objects.filter(product=self.product, color__iexact=color, size__iexact=size)
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error(None, 'Cette variante existe déjà pour ce produit.')
        return cleaned

    def save(self, commit=True):
        variant = super().save(commit=False)
        variant.product = self.product
        variant.color = variant.color.strip()
        variant.size = variant.size.strip()
        if commit:
            variant.save()
        return variant
