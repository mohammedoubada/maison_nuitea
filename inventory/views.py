from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from .models import ProductVariant, StockMovement
from .forms import StockOperationForm


@login_required
def inventory_list(request):
    variants = ProductVariant.objects.filter(is_active=True).select_related('product')
    return render(request, 'inventory/list.html', {'variants': variants})


@login_required
@transaction.atomic
def stock_add(request):
    form = StockOperationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        variant = form.cleaned_data['variant']
        quantity = form.cleaned_data['quantity']
        previous = variant.stock_quantity
        variant.stock_quantity += quantity
        variant.save(update_fields=['stock_quantity'])
        StockMovement.objects.create(product_variant=variant, movement_type='IN', quantity=quantity,
                                     previous_stock=previous, new_stock=variant.stock_quantity,
                                     reason=form.cleaned_data['reason'])
        messages.success(request, f'{quantity} unité(s) ajoutée(s).')
        return redirect('inventory')
    return render(request, 'inventory/operation.html', {'form': form, 'title': 'Ajouter du stock', 'mode': 'IN'})


@login_required
@transaction.atomic
def stock_remove(request):
    form = StockOperationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        variant = form.cleaned_data['variant']
        quantity = form.cleaned_data['quantity']
        if quantity > variant.stock_quantity:
            form.add_error('quantity', 'Stock insuffisant pour cette opération.')
        else:
            previous = variant.stock_quantity
            variant.stock_quantity -= quantity
            variant.save(update_fields=['stock_quantity'])
            StockMovement.objects.create(product_variant=variant, movement_type='OUT', quantity=quantity,
                                         previous_stock=previous, new_stock=variant.stock_quantity,
                                         reason=form.cleaned_data['reason'])
            messages.success(request, f'{quantity} unité(s) retirée(s).')
            return redirect('inventory')
    return render(request, 'inventory/operation.html', {'form': form, 'title': 'Retirer du stock', 'mode': 'OUT'})


@login_required
def movement_history(request):
    movements = StockMovement.objects.select_related('product_variant__product').all()
    return render(request, 'inventory/movements.html', {'movements': movements})


@login_required
def export_inventory(request):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Inventaire'
    headers = ['Produit', 'Référence', 'Couleur', 'Taille', 'SKU', 'Stock disponible', 'Vendues']
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='174A3A')
    for variant in ProductVariant.objects.select_related('product').all():
        ws.append([variant.product.name, variant.product.reference, variant.color, variant.size,
                   variant.sku, variant.stock_quantity, variant.sold_quantity])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="inventaire.xlsx"'
    wb.save(response)
    return response
