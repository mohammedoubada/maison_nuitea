from django.urls import path
from . import views

urlpatterns = [
    path('sales/', views.sales_history, name='sales_history'),
    path('sales/add/', views.sale_create, name='sale_create'),
    path('sales/<int:pk>/', views.sale_detail, name='sale_detail'),
    path('sales/<int:pk>/cancel/', views.sale_cancel, name='sale_cancel'),
    path('sales/export/', views.export_sales, name='export_sales'),
]
