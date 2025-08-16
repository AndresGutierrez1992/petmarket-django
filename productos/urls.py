from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('list/', views.ProductosListView.as_view(), name='list'),
    path('create/', views.producto_create, name='create'),
    path('edit/<int:pk>/', views.producto_edit, name='edit'),
    path('delete/<int:pk>/', views.producto_delete, name='delete'),
    path('logout/', views.admin_logout, name='logout'),
]
