from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import logout
from django.contrib import messages
from django.http import JsonResponse
from .models import Producto
from .forms import ProductoForm

class IndexView(TemplateView):
    template_name = 'index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['productos_destacados'] = Producto.objects.all()[:6]
        return context

def is_admin(user):
    return user.is_staff

class DashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'
    
    def test_func(self):
        return self.request.user.is_staff
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_productos'] = Producto.objects.count()
        context['productos_recientes'] = Producto.objects.all()[:5]
        return context

class ProductosListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Producto
    template_name = 'dashboard/productos_list.html'
    context_object_name = 'productos'
    paginate_by = 10
    
    def test_func(self):
        return self.request.user.is_staff

@login_required
@user_passes_test(is_admin)
def producto_create(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('productos:list')
    else:
        form = ProductoForm()
    return render(request, 'dashboard/producto_form.html', {'form': form, 'title': 'Crear Producto'})

@login_required
@user_passes_test(is_admin)
def producto_edit(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado exitosamente.')
            return redirect('productos:list')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'dashboard/producto_form.html', {'form': form, 'title': 'Editar Producto', 'producto': producto})

@login_required
@user_passes_test(is_admin)
def producto_delete(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado exitosamente.')
        return redirect('productos:list')
    return render(request, 'dashboard/producto_confirm_delete.html', {'producto': producto})

@login_required
@user_passes_test(is_admin)
def admin_logout(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión exitosamente.')
    return redirect('index')


