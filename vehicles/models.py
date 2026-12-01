from django.db import models
from django.conf import settings


class Vehicle(models.Model):
    VEHICLE_TYPES = [
        ('private_car', 'Private Car'),
        ('motorcycle', 'Motorcycle / Scooter'),
        ('puv', 'Public Utility Vehicle (PUV)'),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vehicles'
    )
    plate_number = models.CharField(max_length=20, unique=True)
    make = models.CharField(max_length=50)          # e.g., Honda, Toyota
    model = models.CharField(max_length=50)         # e.g., Click 125i, Vios
    year = models.PositiveIntegerField()
    vehicle_type = models.CharField(
        max_length=20,
        choices=VEHICLE_TYPES,
        default='private_car'
    )
    current_odometer = models.PositiveIntegerField(default=0, help_text="Odometer reading in km")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.make} {self.model} ({self.plate_number})"