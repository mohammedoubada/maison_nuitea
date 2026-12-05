from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render
from django.db.models import Sum, DecimalField
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from products.models import Product
from inventory.models import ProductVariant
from sales.models import Sale, SaleItem


class LoginViewCustom(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True


@login_required
def dashboard(request):
    completed = Sale.objects.filter(is_cancelled=False)
    sale_items = SaleItem.objects.filter(sale__is_cancelled=False)
    revenue = completed.aggregate(total=Coalesce(Sum('total_amount'), 0, output_field=DecimalField(max_digits=14, decimal_places=2)))['total']
    sold = sale_items.aggregate(total=Coalesce(Sum('quantity'), 0))['total']
    cost = sum((item.quantity * item.purchase_price_snapshot for item in sale_items), 0)
    today = timezone.localdate()
    today_revenue = completed.filter(sale_date=today).aggregate(total=Coalesce(Sum('total_amount'), 0, output_field=DecimalField(max_digits=14, decimal_places=2)))['total']
    month_revenue = completed.filter(sale_date__year=today.year, sale_date__month=today.month).aggregate(total=Coalesce(Sum('total_amount'), 0, output_field=DecimalField(max_digits=14, decimal_places=2)))['total']
    recent_sales = completed.prefetch_related('items__product_variant__product')[:6]
    top_products = sale_items.values('product_variant__product__name').annotate(quantity=Sum('quantity')).order_by('-quantity')[:5]
    context = {
        'product_count': Product.objects.filter(is_active=True).count(),
        'total_stock': ProductVariant.objects.aggregate(total=Coalesce(Sum('stock_quantity'), 0))['total'],
        'sold_quantity': sold,
        'revenue': revenue,
        'profit': revenue - cost,
        'today_revenue': today_revenue,
        'month_revenue': month_revenue,
        'recent_sales': recent_sales,
        'top_products': top_products,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def settings_view(request):
    form = PasswordChangeForm(request.user)
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Mot de passe modifié.')
    return render(request, 'accounts/settings.html', {'form': form})
