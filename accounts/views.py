from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CustomUserCreationForm

User = get_user_model()


def _is_admin(user):
    return user.is_authenticated and (user.role == "admin" or user.is_superuser)


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            next_url = request.GET.get("next") or "/vehicles/"
            return redirect(next_url)
    else:
        form = AuthenticationForm(request)
    return render(request, "accounts/login.html", {"form": form})


def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/vehicles/")
    else:
        form = CustomUserCreationForm()
    return render(request, "accounts/register.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard_view(request):
    if _is_admin(request.user):
        return redirect("admin_dashboard")
    return redirect("owner_dashboard")


@login_required
def owner_dashboard_view(request):
    return render(request, "accounts/owner_dashboard.html")


@login_required
def admin_dashboard_view(request):
    if not _is_admin(request.user):
        raise PermissionDenied("You do not have permission to access the admin dashboard.")
    users = User.objects.order_by("-date_joined")
    return render(request, "accounts/admin_dashboard.html", {"users": users})


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"profile_user": request.user})

@login_required
def delete_user_view(request, user_id):
    if not _is_admin(request.user):
        raise PermissionDenied("You do not have permission to delete users.")

    target_user = get_object_or_404(User, pk=user_id)
    if target_user.pk == request.user.pk:
        messages.error(request, "You cannot delete the account you are currently logged into.")
        return redirect("admin_dashboard")

    if request.method == "POST":
        username = target_user.username
        target_user.delete()
        messages.success(request, f"User '{username}' has been deleted.")
        return redirect("admin_dashboard")

    raise PermissionDenied("Delete requires a POST request.")