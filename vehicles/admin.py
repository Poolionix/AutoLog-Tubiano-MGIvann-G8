from django.contrib import admin
from .models import Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'make', 'model', 'year', 'vehicle_type', 'owner', 'current_odometer')
    search_fields = ('plate_number', 'make', 'model', 'owner__username')
    list_filter = ('vehicle_type', 'year')