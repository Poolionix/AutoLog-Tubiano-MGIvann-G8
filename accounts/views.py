from django.shortcuts import render, redirect
from django.contrib.auth import login
from .forms import CustomUserCreationForm

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/admin/')  # We can change this to a dashboard view later!
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})