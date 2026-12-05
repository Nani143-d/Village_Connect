from django.conf import settings
from django.db import models
from django.utils import timezone
import math
import uuid

SERVICE_CHOICES = [
    ("coolie", "Coolie / Agricultural Workers"),
    ("tractor", "Tractor Services"),
    ("jcb", "JCB Services"),
    ("animal_doctor", "Animal Doctor"),
    ("electrician", "Electrician"),
    ("transport", "Transport Services"),
    ("milk", "Milk Orders"),
    ("plumber", "Plumber"),
    ("carpenter", "Carpenter"),
    ("bike_mechanic", "Bike Mechanic"),
]

SERVICE_WORK_CHOICES = {
    "coolie": [
        ("rice_natu", "Rice Natu (నాట్లు వేయడం)"),
        ("kalupu", "Kalupu (కలుపు తీయడం)"),
        ("harvesting", "Harvesting (కోతలు)"),
        ("other", "Other agricultural work"),
    ],
    "tractor": [
        ("ploughing", "Ploughing"), ("rotavator", "Rotavator"),
        ("trolley", "Trolley transport"), ("land_levelling", "Land preparation / levelling"),
        ("other", "Other tractor work"),
    ],
    "jcb": [
        ("digging", "Digging"), ("land_levelling", "Land levelling"),
        ("pond_excavation", "Pond excavation"), ("other", "Other JCB work"),
    ],
    "animal_doctor": [
        ("cow", "Cow treatment"), ("buffalo", "Buffalo treatment"),
        ("goat", "Goat treatment"), ("sheep", "Sheep treatment"),
        ("emergency_visit", "Emergency visit"),
    ],
    "electrician": [
        ("house_wiring", "House wiring"), ("motor_repair", "Motor repair"),
        ("pump_repair", "Pump set repair"), ("other", "Other electrical problem"),
    ],
    "transport": [
        ("goat_transport", "Goat / sheep transport"),
        ("goods_transport", "Agricultural goods transport"),
        ("other", "Other goods transport"),
    ],
    "milk": [
        ("cow_milk", "Cow milk"), ("buffalo_milk", "Buffalo milk"),
    ],
    "plumber": [
        ("tap_leak", "Tap / pipe leakage"), ("bathroom_repair", "Bathroom / toilet repair"),
        ("water_tank", "Water tank installation"), ("pipeline_repair", "Water pipeline repair"),
        ("other", "Other plumbing work"),
    ],
    "carpenter": [
        ("door_window", "Door / window repair"), ("furniture_making", "Furniture making"),
        ("furniture_repair", "Cot / table / chair repair"), ("other", "Other woodwork"),
    ],
    "bike_mechanic": [
        ("breakdown", "Bike breakdown service"), ("puncture", "Puncture repair"),
        ("battery_start", "Battery / starting problem"), ("oil_service", "Oil change / general service"),
        ("other", "Other bike repair"),
    ],
}

WORK_CHOICES = list(dict((value, (value, label)) for choices in SERVICE_WORK_CHOICES.values() for value, label in choices).values())

class ProviderProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    village = models.CharField(max_length=100)
    service_type = models.CharField(max_length=30, choices=SERVICE_CHOICES)
    description = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    available_from = models.TimeField(default="06:00")
    available_to = models.TimeField(default="18:00")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.get_service_type_display()}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"), ("accepted", "Accepted"),
        ("rejected", "Rejected"), ("in_progress", "In Progress"),
        ("completed", "Completed"), ("cancelled", "Cancelled"),
    ]
    order_id = models.CharField(max_length=12, unique=True, editable=False)
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_bookings")
    provider = models.ForeignKey(ProviderProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    service_type = models.CharField(max_length=30, choices=SERVICE_CHOICES)
    work_type = models.CharField(max_length=30, choices=WORK_CHOICES, default="other")
    details = models.TextField(blank=True)
    village = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    latitude = models.FloatField()
    longitude = models.FloatField()
    booking_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    quantity = models.PositiveIntegerField(default=1, help_text="Workers, hours, or milk litres as appropriate")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.order_id:
            self.order_id = "VC" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.order_id

class BookingStatusLog(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="status_logs")
    status = models.CharField(max_length=20)
    note = models.CharField(max_length=255, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.booking.order_id}: {self.status}"

def distance_km(lat1, lon1, lat2, lon2):
    radius = 6371
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * radius * math.asin(math.sqrt(a))
