from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('list/', views.ProductosListView.as_view(), name='list'),
    path('create/', views.producto_create, name='create'),
    path('edit/<int:pk>/', views.producto_edit, name='edit'),
    path('delete/<int:pk>/', views.producto_delete, name='delete'),
    # path('logout/', views.admin_logout, name='logout'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('password-reset/', views.PasswordResetView.as_view(), name='password_reset'),
    path('delete-user/', views.delete_user, name='delete_user'),
    path('extra-data/', views.ExtraDataView.as_view(), name='extra_data'),
    path('logout/', views.logout_view, name='logout'),
]
