from django.urls import path
from .views import (
    register_view,
    CustomLoginView,
    CustomLogoutView,
    admin_dashboard,
    owner_dashboard,
    profile_view,
)

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('owner-dashboard/', owner_dashboard, name='owner_dashboard'),
    path('profile/', profile_view, name='profile'),
]