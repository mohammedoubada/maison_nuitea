from django import forms
from django.utils import timezone
from inventory.models import ProductVariant


class SaleForm(forms.Form):
    sale_date = forms.DateField(label='Date', initial=timezone.localdate, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    variant = forms.ModelChoiceField(queryset=ProductVariant.objects.filter(is_active=True).select_related('product'),
                                     label='Produit / Couleur / Taille', widget=forms.Select(attrs={'class': 'form-control'}))
    quantity = forms.IntegerField(min_value=1, initial=1, label='Quantité', widget=forms.NumberInput(attrs={'class': 'form-control'}))
    unit_price = forms.DecimalField(min_value=0, decimal_places=2, label='Prix de vente unitaire',
                                    widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))
    customer_name = forms.CharField(max_length=160, required=False, label='Client', widget=forms.TextInput(attrs={'class': 'form-control'}))
    notes = forms.CharField(required=False, label='Notes', widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
