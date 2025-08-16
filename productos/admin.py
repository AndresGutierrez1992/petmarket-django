from django.contrib import admin
from .models import Producto

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio', 'stock', 'fecha_creacion']
    list_filter = ['fecha_creacion', 'stock']
    search_fields = ['nombre']
    ordering = ['-fecha_creacion']