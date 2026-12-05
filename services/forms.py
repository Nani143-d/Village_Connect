from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .models import Booking, ProviderProfile, SERVICE_CHOICES, WORK_CHOICES, SERVICE_WORK_CHOICES

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class ProviderForm(forms.ModelForm):
    class Meta:
        model = ProviderProfile
        exclude = ("user",)
        widgets = {
            "available_from": forms.TimeInput(attrs={"type": "time"}),
            "available_to": forms.TimeInput(attrs={"type": "time"}),
            "latitude": forms.NumberInput(attrs={"step": "any"}),
            "longitude": forms.NumberInput(attrs={"step": "any"}),
        }

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("service_type", "work_type", "details", "village", "phone",
                  "latitude", "longitude", "booking_date", "start_time", "end_time", "quantity")
        widgets = {
            "booking_date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "latitude": forms.NumberInput(attrs={"step": "any", "id": "id_latitude"}),
            "longitude": forms.NumberInput(attrs={"step": "any", "id": "id_longitude"}),
            "details": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe the work or delivery instructions"}),
        }

    def __init__(self, *args, service_type=None, **kwargs):
        super().__init__(*args, **kwargs)
        selected_service = service_type or self.data.get("service_type") or self.initial.get("service_type")
        if selected_service in SERVICE_WORK_CHOICES:
            self.fields["service_type"].initial = selected_service
            self.fields["service_type"].widget = forms.HiddenInput()
            self.fields["service_type"].choices = [choice for choice in SERVICE_CHOICES if choice[0] == selected_service]
            self.fields["work_type"].choices = SERVICE_WORK_CHOICES[selected_service]
            self.fields["work_type"].required = True

    def clean(self):
        data = super().clean()
        service = data.get("service_type")
        work = data.get("work_type")
        if service in SERVICE_WORK_CHOICES and work and work not in dict(SERVICE_WORK_CHOICES[service]):
            self.add_error("work_type", "Choose an option for the selected service.")
        start, end = data.get("start_time"), data.get("end_time")
        day = data.get("booking_date")
        if start and end and end <= start:
            self.add_error("end_time", "End time must be later than start time.")
        if day and day < timezone.localdate():
            self.add_error("booking_date", "Please choose today or a future date.")
        if service == "milk" and data.get("quantity", 0) < 1:
            self.add_error("quantity", "Enter milk quantity in litres.")
        return data
