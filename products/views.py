from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from .models import Product
from .forms import ProductForm, VariantForm
from inventory.models import ProductVariant


@login_required
def product_list(request):
    search = request.GET.get('q', '').strip()
    products = Product.objects.all()
    if search:
        products = products.filter(name__icontains=search) | products.filter(reference__icontains=search)
    return render(request, 'products/list.html', {'products': products, 'search': search})


@login_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        product = form.save()
        messages.success(request, 'Produit créé.')
        return redirect('product_detail', pk=product.pk)
    return render(request, 'products/form.html', {'form': form, 'title': 'Ajouter un produit'})


@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    variant_form = VariantForm(request.POST or None, product=product)
    if request.method == 'POST' and 'add_variant' in request.POST:
        variant_form = VariantForm(request.POST, product=product)
        if variant_form.is_valid():
            variant_form.save()
            messages.success(request, 'Variante ajoutée.')
            return redirect('product_detail', pk=pk)
    return render(request, 'products/detail.html', {'product': product, 'variant_form': variant_form})


@login_required
def variant_edit(request, pk):
    variant = get_object_or_404(ProductVariant, pk=pk)
    form = VariantForm(request.POST or None, instance=variant, product=variant.product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Variante modifiée.')
        return redirect('product_detail', pk=variant.product.pk)
    return render(request, 'products/variant_form.html', {'form': form, 'variant': variant, 'product': variant.product})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Produit modifié.')
        return redirect('product_detail', pk=pk)
    return render(request, 'products/form.html', {'form': form, 'title': 'Modifier le produit', 'product': product})


@login_required
def product_archive(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save(update_fields=['is_active'])
    messages.success(request, 'Statut du produit modifié.')
    return redirect('product_detail', pk=pk)
