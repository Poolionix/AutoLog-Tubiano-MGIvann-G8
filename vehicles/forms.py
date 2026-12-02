from django import forms
from django.utils import timezone
from .models import Vehicle


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            "plate_number",
            "vehicle_type",
            "make",
            "model_name",
            "year",
            "current_odometer",
            "status",
        ]
        widgets = {
            "plate_number": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., ABC 1234 or 123 ABC",
                }
            ),
            "vehicle_type": forms.Select(attrs={"class": "form-select"}),
            "make": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Honda, Toyota"}
            ),
            "model_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Click 125i, Vios"}
            ),
            "year": forms.NumberInput(
                attrs={"class": "form-control", "min": 1950, "max": timezone.now().year + 1}
            ),
            "current_odometer": forms.NumberInput(
                attrs={"class": "form-control", "min": 0}
            ),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_plate_number(self):
        plate = (self.cleaned_data.get("plate_number") or "").strip().upper()
        if len(plate) < 3:
            raise forms.ValidationError("Plate number must be at least 3 characters.")

        qs = Vehicle.objects.filter(plate_number__iexact=plate)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A vehicle with this plate number already exists.")
        return plate

    def clean_make(self):
        make = (self.cleaned_data.get("make") or "").strip()
        if not make:
            raise forms.ValidationError("Vehicle make cannot be blank.")
        return make

    def clean_model_name(self):
        model_name = (self.cleaned_data.get("model_name") or "").strip()
        if not model_name:
            raise forms.ValidationError("Vehicle model cannot be blank.")
        return model_name

    def clean_year(self):
        year = self.cleaned_data.get("year")
        max_year = timezone.now().year + 1
        if year is None or year < 1950 or year > max_year:
            raise forms.ValidationError(f"Year must be between 1950 and {max_year}.")
        return year

    def clean_current_odometer(self):
        odo = self.cleaned_data.get("current_odometer")
        if odo is None or odo < 0:
            raise forms.ValidationError("Odometer reading cannot be negative.")
        if self.instance and self.instance.pk and odo < self.instance.current_odometer:
            raise forms.ValidationError(
                f"Odometer reading cannot be lower than the current reading ({self.instance.current_odometer} km)."
            )
        return odo