from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView, ListView
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import logout,authenticate,login
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import Producto, Perfil
from .forms import ProductoForm
from django.views import View
from django.core.mail import send_mail
from django.conf import settings
import random
import string


class IndexView(TemplateView):
    template_name = 'index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['productos'] = Producto.objects.all()  # O filtra los destacados si tienes ese campo
        return context

def is_admin(user):
    return user.is_staff

class DashboardView(TemplateView):
    template_name = 'dashboard/dashboard.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('productos:login')
        return super().dispatch(request, *args, **kwargs)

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

class LoginRegisterView(View):
    def get(self, request):
        return render(request, 'dashboard/login_register.html')

    def post(self, request):
        action = request.POST.get('action')
        if action == 'login':
            email = request.POST.get('email')
            password = request.POST.get('password')
            user = authenticate(request, username=email, password=password)
            if user:
                login(request, user)
                return redirect('productos:dashboard')
            messages.error(request, 'Credenciales incorrectas')
        elif action == 'register':
            email = request.POST.get('email')
            password = request.POST.get('password')
            if User.objects.filter(username=email).exists():
                messages.error(request, 'El usuario ya existe')
            else:
                user = User.objects.create_user(username=email, email=email, password=password)
                login(request, user)
                return redirect('productos:dashboard')
        return render(request, 'dashboard/login_register.html')

def delete_user(request):
    if request.method == 'POST' and request.user.is_authenticated:
        request.user.delete()
        logout(request)
        messages.success(request, 'Tu cuenta ha sido eliminada.')
        return redirect('index')
    return redirect('index')

class PasswordResetView(View):
    def get(self, request):
        return render(request, 'dashboard/password_reset.html')
    def post(self, request):
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            # Genera una contraseña temporal
            temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            user.set_password(temp_password)
            user.save()
            # Envía el correo al usuario
            send_mail(
                'Recuperación de contraseña',
                f'Tu nueva contraseña temporal es: {temp_password}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'Se ha enviado un correo de recuperación.')
        except User.DoesNotExist:
            messages.error(request, 'El correo no está relacionado con ninguna cuenta.')
        return render(request, 'dashboard/password_reset.html')

class LoginView(View):
    def get(self, request):
        return render(request, 'dashboard/login.html')
    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            if email == 'andresbmx11@gmail.com':
                return redirect('productos:dashboard')
            else:
                return redirect('index')
        messages.error(request, 'Credenciales incorrectas')
        return render(request, 'dashboard/login.html')

class RegisterView(View):
    def get(self, request):
        return render(request, 'dashboard/register.html')
    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        if User.objects.filter(username=email).exists():
            messages.error(request, 'El usuario ya existe')
            return render(request, 'dashboard/register.html')
        user = User.objects.create_user(username=email, email=email, password=password)
        login(request, user)
        return redirect('productos:extra_data')

class ExtraDataView(View):
    def get(self, request):
        perfil = Perfil.objects.filter(user=request.user).first()
        return render(request, 'dashboard/extra_data.html', {'perfil': perfil})
    def post(self, request):
        telefono = request.POST.get('telefono')
        direccion = request.POST.get('direccion')
        perfil, created = Perfil.objects.get_or_create(user=request.user)
        perfil.telefono = telefono
        perfil.direccion = direccion
        perfil.save()
        messages.success(request, '¡Datos actualizados!')
        return redirect('index')

def delete_user(request):
    if request.method == 'POST' and request.user.is_authenticated:
        request.user.delete()
        logout(request)
        messages.success(request, 'Tu cuenta ha sido eliminada.')
        return redirect('index')
    return redirect('index')

def logout_view(request):
    logout(request)
    messages.success(request, 'Sesión cerrada correctamente.')
    return redirect('index')