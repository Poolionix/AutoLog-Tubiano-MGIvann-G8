from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import CustomUserCreationForm, ProfileUpdateForm
from .decorators import role_required
from .models import CustomUser


def redirect_user_by_role(user):
    if user.role == 'admin':
        return redirect('admin_dashboard')
    return redirect('owner_dashboard')


def register_view(request):
    if request.user.is_authenticated:
        return redirect_user_by_role(request.user)

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to AutoLog, {user.username}! Your account has been created.")
            return redirect_user_by_role(user)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        if self.request.user.role == 'admin':
            return reverse_lazy('admin_dashboard')
        return reverse_lazy('owner_dashboard')

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password. Please try again.")
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    next_page = 'login'


@login_required
@role_required('admin')
def admin_dashboard(request):
    all_users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'accounts/admin_dashboard.html', {'users': all_users})


@login_required
@role_required('owner')
def owner_dashboard(request):
    return render(request, 'accounts/owner_dashboard.html')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please fix the errors below to update your profile.")
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})