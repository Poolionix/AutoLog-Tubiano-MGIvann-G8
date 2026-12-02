from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def max_vehicle_year():
    return timezone.now().year + 1


class Vehicle(models.Model):
    VEHICLE_TYPE_CHOICES = [
        ("motorcycle", "Motorcycle"),
        ("car", "Car / Sedan / SUV"),
        ("van", "Van"),
        ("truck", "Truck"),
        ("puv", "PUV / Jeepney / Tricycle"),
        ("other", "Other"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("maintenance", "In Maintenance"),
        ("inactive", "Inactive"),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vehicles",
    )
    plate_number = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(
        max_length=20,
        choices=VEHICLE_TYPE_CHOICES,
        default="car",
    )
    make = models.CharField(max_length=60)
    model_name = models.CharField(max_length=60)
    year = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1950),
            MaxValueValidator(max_vehicle_year),
        ]
    )
    current_odometer = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Odometer reading in kilometers (km)",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.plate_number:
            self.plate_number = self.plate_number.strip().upper()
        if self.make:
            self.make = self.make.strip()
        if self.model_name:
            self.model_name = self.model_name.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.plate_number} - {self.make} {self.model_name} ({self.year})"