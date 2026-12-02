from django.contrib.auth import get_user_model
from django.template.context import BaseContext
from django.test import TestCase
from django.urls import reverse

from .models import Vehicle


def _safe_context_copy(self):
    duplicate = self.__class__.__new__(self.__class__)
    duplicate.__dict__.update(self.__dict__)
    duplicate.dicts = self.dicts[:]
    return duplicate


BaseContext.__copy__ = _safe_context_copy

User = get_user_model()


class VehicleHardeningTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner1",
            password="StrongPassword123!",
            role="owner",
        )
        self.other_user = User.objects.create_user(
            username="owner2",
            password="StrongPassword123!",
            role="owner",
        )
        self.admin_user = User.objects.create_user(
            username="admin1",
            password="StrongPassword123!",
            role="admin",
            is_staff=True,
        )
        self.vehicle = Vehicle.objects.create(
            owner=self.owner,
            plate_number="ABC 1234",
            vehicle_type="car",
            make="Toyota",
            model_name="Vios",
            year=2022,
            current_odometer=15000,
            status="active",
        )

    def test_vehicle_list_requires_login(self):
        response = self.client.get(reverse("vehicles:vehicle_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_vehicle_create_requires_login(self):
        response = self.client.post(
            reverse("vehicles:vehicle_create"),
            {
                "plate_number": "XYZ 9999",
                "vehicle_type": "motorcycle",
                "make": "Honda",
                "model_name": "Click 125i",
                "year": 2024,
                "current_odometer": 500,
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)
        self.assertFalse(Vehicle.objects.filter(plate_number="XYZ 9999").exists())

    def test_valid_vehicle_creation(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(
            reverse("vehicles:vehicle_create"),
            {
                "plate_number": "  xyz 7890 ",
                "vehicle_type": "motorcycle",
                "make": " Honda ",
                "model_name": " Click 125i ",
                "year": 2024,
                "current_odometer": 1200,
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 302)
        created = Vehicle.objects.get(plate_number="XYZ 7890")
        self.assertEqual(created.owner, self.owner)
        self.assertEqual(created.make, "Honda")
        self.assertEqual(created.model_name, "Click 125i")

    def test_invalid_vehicle_creation_blank_and_negative_odometer(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(
            reverse("vehicles:vehicle_create"),
            {
                "plate_number": "BAD 123",
                "vehicle_type": "car",
                "make": "   ",
                "model_name": "   ",
                "year": 2023,
                "current_odometer": -10,
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Vehicle.objects.filter(plate_number="BAD 123").exists())

    def test_duplicate_plate_number_rejected(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(
            reverse("vehicles:vehicle_create"),
            {
                "plate_number": "abc 1234",
                "vehicle_type": "car",
                "make": "Nissan",
                "model_name": "Almera",
                "year": 2022,
                "current_odometer": 100,
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Vehicle.objects.filter(plate_number="ABC 1234").count(), 1)

    def test_valid_vehicle_update_increases_odometer(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(
            reverse("vehicles:vehicle_update", args=[self.vehicle.pk]),
            {
                "plate_number": "ABC 1234",
                "vehicle_type": "car",
                "make": "Toyota",
                "model_name": "Vios",
                "year": 2022,
                "current_odometer": 16500,
                "status": "maintenance",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 16500)
        self.assertEqual(self.vehicle.status, "maintenance")

    def test_invalid_vehicle_update_rollback_odometer_rejected(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(
            reverse("vehicles:vehicle_update", args=[self.vehicle.pk]),
            {
                "plate_number": "ABC 1234",
                "vehicle_type": "car",
                "make": "Toyota",
                "model_name": "Vios",
                "year": 2022,
                "current_odometer": 12000,
                "status": "active",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 15000)

    def test_other_user_cannot_view_edit_or_delete_vehicle(self):
        self.client.login(username="owner2", password="StrongPassword123!")

        detail_resp = self.client.get(reverse("vehicles:vehicle_detail", args=[self.vehicle.pk]))
        self.assertEqual(detail_resp.status_code, 403)

        edit_resp = self.client.post(
            reverse("vehicles:vehicle_update", args=[self.vehicle.pk]),
            {
                "plate_number": "ABC 1234",
                "vehicle_type": "car",
                "make": "Hacked",
                "model_name": "Car",
                "year": 2022,
                "current_odometer": 20000,
                "status": "active",
            },
        )
        self.assertEqual(edit_resp.status_code, 403)

        delete_resp = self.client.post(reverse("vehicles:vehicle_delete", args=[self.vehicle.pk]))
        self.assertEqual(delete_resp.status_code, 403)

        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.make, "Toyota")

    def test_owner_can_delete_own_vehicle_via_post(self):
        self.client.login(username="owner1", password="StrongPassword123!")
        response = self.client.post(reverse("vehicles:vehicle_delete", args=[self.vehicle.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Vehicle.objects.filter(pk=self.vehicle.pk).exists())

    def test_admin_can_view_another_owners_vehicle(self):
        self.client.login(username="admin1", password="StrongPassword123!")
        response = self.client.get(reverse("vehicles:vehicle_detail", args=[self.vehicle.pk]))
        self.assertEqual(response.status_code, 200)