from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from .models import Sale, SaleItem
from .forms import SaleForm
from inventory.models import StockMovement, ProductVariant


@login_required
def sales_history(request):
    sales = Sale.objects.prefetch_related('items__product_variant').all()
    product = request.GET.get('product')
    size = request.GET.get('size')
    color = request.GET.get('color')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    search = request.GET.get('q', '').strip()
    if product:
        sales = sales.filter(items__product_variant__product_id=product)
    if size:
        sales = sales.filter(items__product_variant__size__icontains=size)
    if color:
        sales = sales.filter(items__product_variant__color__icontains=color)
    if date_from:
        sales = sales.filter(sale_date__gte=date_from)
    if date_to:
        sales = sales.filter(sale_date__lte=date_to)
    if search:
        sales = sales.filter(reference__icontains=search) | sales.filter(customer_name__icontains=search)
    sales = sales.distinct()
    return render(request, 'sales/history.html', {'sales': sales})


@login_required
@transaction.atomic
def sale_create(request):
    form = SaleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        variant = ProductVariant.objects.select_for_update().select_related('product').get(pk=form.cleaned_data['variant'].pk)
        quantity = form.cleaned_data['quantity']
        if quantity > variant.stock_quantity:
            form.add_error('quantity', 'Stock insuffisant pour cette variante.')
        else:
            sale = Sale.objects.create(
                sale_date=form.cleaned_data['sale_date'],
                customer_name=form.cleaned_data['customer_name'],
                notes=form.cleaned_data['notes'],
            )
            item = SaleItem.objects.create(
                sale=sale,
                product_variant=variant,
                quantity=quantity,
                unit_price=form.cleaned_data['unit_price'],
                purchase_price_snapshot=variant.product.purchase_price,
            )
            previous = variant.stock_quantity
            variant.stock_quantity -= quantity
            variant.sold_quantity += quantity
            variant.save(update_fields=['stock_quantity', 'sold_quantity'])
            StockMovement.objects.create(product_variant=variant, movement_type='SALE', quantity=quantity,
                                         previous_stock=previous, new_stock=variant.stock_quantity,
                                         reason=f'Vente {sale.reference}')
            sale.total_amount = item.total_amount
            sale.save(update_fields=['total_amount'])
            messages.success(request, f'Vente {sale.reference} enregistrée.')
            return redirect('sale_detail', pk=sale.pk)
    return render(request, 'sales/form.html', {'form': form, 'title': 'Nouvelle vente'})


@login_required
def sale_detail(request, pk):
    sale = get_object_or_404(Sale.objects.prefetch_related('items__product_variant'), pk=pk)
    return render(request, 'sales/detail.html', {'sale': sale})


@login_required
@transaction.atomic
def sale_cancel(request, pk):
    sale = get_object_or_404(Sale.objects.select_for_update().prefetch_related('items'), pk=pk)
    if request.method == 'POST':
        if sale.is_cancelled:
            messages.warning(request, 'Cette vente est déjà annulée.')
        else:
            for item in sale.items.all():
                variant = item.product_variant
                previous = variant.stock_quantity
                variant.stock_quantity += item.quantity
                variant.sold_quantity = max(0, variant.sold_quantity - item.quantity)
                variant.save(update_fields=['stock_quantity', 'sold_quantity'])
                StockMovement.objects.create(product_variant=variant, movement_type='CORRECTION', quantity=item.quantity,
                                             previous_stock=previous, new_stock=variant.stock_quantity,
                                             reason=f'Annulation {sale.reference}')
            sale.is_cancelled = True
            sale.save(update_fields=['is_cancelled'])
            messages.success(request, 'Vente annulée et stock restauré.')
        return redirect('sale_detail', pk=pk)
    return render(request, 'sales/cancel.html', {'sale': sale})


@login_required
def export_sales(request):
    wb = Workbook()
    ws = wb.active
    ws.title = 'Ventes'
    headers = ['Référence', 'Date', 'Client', 'Produit', 'Couleur', 'Taille', 'Quantité', 'Prix unitaire', 'Total', 'Statut']
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='174A3A')
    for sale in Sale.objects.prefetch_related('items__product_variant').all():
        for item in sale.items.all():
            v = item.product_variant
            ws.append([sale.reference, sale.sale_date.strftime('%d/%m/%Y'), sale.customer_name,
                       v.product.name, v.color, v.size, item.quantity, float(item.unit_price),
                       float(item.total_amount), 'Annulée' if sale.is_cancelled else 'Complétée'])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="ventes.xlsx"'
    wb.save(response)
    return response
