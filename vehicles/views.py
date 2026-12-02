from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import VehicleForm
from .models import Vehicle


def _is_admin(user):
    return getattr(user, "role", None) == "admin" or user.is_superuser


def _can_manage_vehicle(user, vehicle):
    return _is_admin(user) or vehicle.owner_id == user.id


@login_required
def vehicle_list(request):
    query = (request.GET.get("q") or "").strip()

    if _is_admin(request.user):
        vehicles = Vehicle.objects.select_related("owner").all()
    else:
        vehicles = Vehicle.objects.select_related("owner").filter(owner=request.user)

    if query:
        vehicles = vehicles.filter(
            Q(plate_number__icontains=query)
            | Q(make__icontains=query)
            | Q(model_name__icontains=query)
        )

    context = {
        "vehicles": vehicles,
        "query": query,
        "is_admin": _is_admin(request.user),
    }
    return render(request, "vehicles/vehicle_list.html", context)


@login_required
def vehicle_detail(request, pk):
    vehicle = get_object_or_404(Vehicle.objects.select_related("owner"), pk=pk)
    if not _can_manage_vehicle(request.user, vehicle):
        raise PermissionDenied("You do not have permission to view this vehicle.")

    return render(
        request,
        "vehicles/vehicle_detail.html",
        {"vehicle": vehicle, "is_admin": _is_admin(request.user)},
    )


@login_required
def vehicle_create(request):
    if request.method == "POST":
        form = VehicleForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                vehicle = form.save(commit=False)
                vehicle.owner = request.user
                vehicle.save()
            messages.success(request, f"Vehicle {vehicle.plate_number} added successfully.")
            return redirect("vehicles:vehicle_detail", pk=vehicle.pk)
        messages.error(request, "Please correct the errors below.")
    else:
        form = VehicleForm()

    return render(
        request,
        "vehicles/vehicle_form.html",
        {"form": form, "form_title": "Add Vehicle", "submit_label": "Save Vehicle"},
    )


@login_required
def vehicle_update(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if not _can_manage_vehicle(request.user, vehicle):
        raise PermissionDenied("You do not have permission to edit this vehicle.")

    if request.method == "POST":
        form = VehicleForm(request.POST, instance=vehicle)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, f"Vehicle {vehicle.plate_number} updated successfully.")
            return redirect("vehicles:vehicle_detail", pk=vehicle.pk)
        messages.error(request, "Please correct the errors below.")
    else:
        form = VehicleForm(instance=vehicle)

    return render(
        request,
        "vehicles/vehicle_form.html",
        {
            "form": form,
            "vehicle": vehicle,
            "form_title": f"Edit Vehicle ({vehicle.plate_number})",
            "submit_label": "Update Vehicle",
        },
    )


@login_required
def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if not _can_manage_vehicle(request.user, vehicle):
        raise PermissionDenied("You do not have permission to delete this vehicle.")

    if request.method == "POST":
        with transaction.atomic():
            plate = vehicle.plate_number
            vehicle.delete()
        messages.success(request, f"Vehicle {plate} deleted.")
        return redirect("vehicles:vehicle_list")

    return render(request, "vehicles/vehicle_confirm_delete.html", {"vehicle": vehicle})