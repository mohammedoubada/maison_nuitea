from django.urls import path
from . import views

urlpatterns = [
    path('inventory/', views.inventory_list, name='inventory'),
    path('inventory/add/', views.stock_add, name='stock_add'),
    path('inventory/remove/', views.stock_remove, name='stock_remove'),
    path('inventory/movements/', views.movement_history, name='movement_history'),
    path('inventory/export/', views.export_inventory, name='export_inventory'),
]
