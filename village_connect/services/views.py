from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .forms import RegisterForm, ProviderForm, BookingForm
from .models import Booking, BookingStatusLog, ProviderProfile, SERVICE_CHOICES, SERVICE_WORK_CHOICES, distance_km

def home(request):
    service_cards = [
        ("coolie", "👩‍🌾", "Coolie Workers", "Rice Natu, Kalupu and harvesting.", "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=900&q=80"),
        ("tractor", "🚜", "Tractor Services", "Ploughing, rotavator and trolley work.", "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=900&q=80"),
        ("jcb", "🏗️", "JCB Services", "Digging, levelling and excavation.", "https://images.unsplash.com/photo-1580901368919-7738efb0f87e?auto=format&fit=crop&w=900&q=80"),
        ("animal_doctor", "🐄", "Animal Doctor", "Care for cows, buffaloes, goats and sheep.", "https://images.unsplash.com/photo-1524024973431-2ad916746881?auto=format&fit=crop&w=900&q=80"),
        ("electrician", "⚡", "Electrician", "House wiring, motor and pump repairs.", "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=900&q=80"),
        ("transport", "🚚", "Transport Services", "Goat, sheep and agricultural goods transport.", "https://images.unsplash.com/photo-1519003722824-194d4455a60c?auto=format&fit=crop&w=900&q=80"),
        ("milk", "🥛", "Milk Orders", "Fresh cow or buffalo milk orders.", "https://images.unsplash.com/photo-1563636619-e9143da7973b?auto=format&fit=crop&w=900&q=80"),
        ("plumber", "🔧", "Plumber", "Tap, pipe and bathroom repairs.", "https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?auto=format&fit=crop&w=900&q=80"),
        ("carpenter", "🪚", "Carpenter", "Door, window and furniture repairs.", "https://images.unsplash.com/photo-1504148455328-c376907d081c?auto=format&fit=crop&w=900&q=80"),
        ("bike_mechanic", "🏍️", "Bike Mechanic", "Breakdown, puncture and bike servicing.", "https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=900&q=80"),
    ]
    return render(request, "services/home.html", {
        "village_name": settings.MAIN_VILLAGE_NAME,
        "radius": settings.SERVICE_RADIUS_KM,
        "service_cards": service_cards,
    })

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. Welcome to Village Connect!")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    bookings = Booking.objects.filter(customer=request.user).order_by("-created_at")
    profile = ProviderProfile.objects.filter(user=request.user).first()
    return render(request, "services/dashboard.html", {"bookings": bookings, "profile": profile})

@login_required
def provider_register(request):
    existing = ProviderProfile.objects.filter(user=request.user).first()
    if request.method == "POST":
        form = ProviderForm(request.POST, instance=existing)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            messages.success(request, "Your provider profile is saved.")
            return redirect("dashboard")
    else:
        form = ProviderForm(instance=existing)
    return render(request, "services/provider_form.html", {"form": form})

@login_required
def book_service(request, service_type=None):
    if service_type and service_type not in dict(SERVICE_CHOICES):
        return redirect("home")
    if request.method == "POST":
        form = BookingForm(request.POST, service_type=service_type)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customer = request.user
            # Choose the nearest active provider of the requested service inside configured radius.
            candidates = ProviderProfile.objects.filter(
                service_type=booking.service_type, is_active=True
            )
            nearest, nearest_distance = None, None
            for provider in candidates:
                km = distance_km(booking.latitude, booking.longitude, provider.latitude, provider.longitude)
                if km <= settings.SERVICE_RADIUS_KM and (nearest_distance is None or km < nearest_distance):
                    nearest, nearest_distance = provider, km
            if nearest:
                booking.provider = nearest
                # Basic provider working-hours check. Provider may still confirm the requested slot.
                if booking.start_time < nearest.available_from or booking.end_time > nearest.available_to:
                    messages.warning(request, "The nearest provider's working hours may not cover this slot. Booking sent for confirmation.")
            booking.save()
            BookingStatusLog.objects.create(booking=booking, status=booking.status, note="Booking request created", updated_by=request.user)
            if not nearest:
                messages.warning(request, "Order placed, but no matching provider was found within 20 KM yet. Admin can assign one.")
            else:
                messages.success(request, f"Order placed! Provider: {nearest.user.username}.")
            return redirect("booking_detail", order_id=booking.order_id)
    else:
        form = BookingForm(service_type=service_type)
    selected_service = dict(SERVICE_CHOICES).get(service_type) if service_type else None
    return render(request, "services/booking_form.html", {
        "form": form, "radius": settings.SERVICE_RADIUS_KM,
        "selected_service": selected_service,
        "service_work_choices": SERVICE_WORK_CHOICES.get(service_type, []),
        "settings_latitude": settings.MAIN_VILLAGE_LATITUDE,
        "settings_longitude": settings.MAIN_VILLAGE_LONGITUDE,
    })

@login_required
def booking_detail(request, order_id):
    booking = get_object_or_404(Booking, order_id=order_id)
    if booking.customer != request.user and (not hasattr(request.user, "providerprofile") or booking.provider_id != request.user.providerprofile.id) and not request.user.is_staff:
        return HttpResponseForbidden("You cannot view this booking.")
    return render(request, "services/booking_detail.html", {"booking": booking, "status_logs": booking.status_logs.select_related("updated_by")})

@login_required
def provider_orders(request):
    profile = ProviderProfile.objects.filter(user=request.user).first()
    if not profile:
        messages.info(request, "Register as a provider to view service requests.")
        return redirect("provider_register")
    bookings = profile.bookings.exclude(status__in=["cancelled"]).select_related("customer").order_by("booking_date", "start_time")
    stats = {
        "pending_count": bookings.filter(status="pending").count(),
        "accepted_count": bookings.filter(status="accepted").count(),
        "active_count": bookings.filter(status="in_progress").count(),
        "completed_count": bookings.filter(status="completed").count(),
    }
    return render(request, "services/provider_orders.html", {"bookings": bookings, "stats": stats, "profile": profile})

@login_required
def update_booking(request, booking_id, action):
    profile = ProviderProfile.objects.filter(user=request.user).first()
    if not profile:
        return HttpResponseForbidden("Provider account required.")
    booking = get_object_or_404(Booking, id=booking_id, provider=profile)
    allowed = {"accept": "accepted", "reject": "rejected", "start": "in_progress", "complete": "completed"}
    if request.method != "POST" or action not in allowed:
        return HttpResponseForbidden("Invalid action.")
    # Enforce valid status transitions; providers cannot reopen completed/rejected orders.
    transitions = {
        "pending": {"accept", "reject"},
        "accepted": {"start"},
        "in_progress": {"complete"},
    }
    if action not in transitions.get(booking.status, set()):
        messages.error(request, "This booking cannot be changed from its current status.")
        return redirect("provider_orders")
    booking.status = allowed[action]
    booking.save(update_fields=["status"])
    BookingStatusLog.objects.create(booking=booking, status=booking.status, note=f"Provider {booking.get_status_display().lower()} the request", updated_by=request.user)
    messages.success(request, f"Booking {booking.order_id} updated.")
    return redirect("provider_orders")


@login_required
def cancel_booking(request, order_id):
    if request.method != "POST":
        return HttpResponseForbidden("Invalid request method.")
    booking = get_object_or_404(Booking, order_id=order_id, customer=request.user)
    if booking.status != "pending":
        messages.error(request, "Only pending bookings can be cancelled. Contact the provider if it has already been accepted.")
    else:
        booking.status = "cancelled"
        booking.save(update_fields=["status"])
        BookingStatusLog.objects.create(booking=booking, status="cancelled", note="Cancelled by customer", updated_by=request.user)
        messages.success(request, f"Booking {booking.order_id} was cancelled.")
    return redirect("booking_detail", order_id=booking.order_id)
