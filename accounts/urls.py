from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("dashboard/owner/", views.owner_dashboard_view, name="owner_dashboard"),
    path("dashboard/admin/", views.admin_dashboard_view, name="admin_dashboard"),
    path("profile/", views.profile_view, name="profile"),
    path("dashboard/admin/users/<int:user_id>/delete/", views.delete_user_view, name="delete_user"),
]