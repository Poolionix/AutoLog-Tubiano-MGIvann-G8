from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(allowed_role):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role != allowed_role:
                messages.error(request, "Access denied: You do not have permission to view that dashboard.")
                if request.user.role == 'admin':
                    return redirect('admin_dashboard')
                return redirect('owner_dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator