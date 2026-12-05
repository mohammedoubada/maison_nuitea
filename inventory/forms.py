from django import forms
from .models import ProductVariant


class StockOperationForm(forms.Form):
    variant = forms.ModelChoiceField(
        queryset=ProductVariant.objects.filter(is_active=True).select_related('product'),
        label='Produit / Couleur / Taille',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    quantity = forms.IntegerField(min_value=1, label='Quantité', widget=forms.NumberInput(attrs={'class': 'form-control'}))
    reason = forms.CharField(max_length=255, label='Motif', required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
