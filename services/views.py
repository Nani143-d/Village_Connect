from django.conf import settings
from django.contrib import messages
from django.core import signing
from django.core.mail import send_mail, EmailMultiAlternatives
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils.html import escape

from .forms import RegisterForm, ProviderForm, BookingForm
from .models import (
    Booking,
    BookingStatusLog,
    ProviderProfile,
    SERVICE_CHOICES,
    SERVICE_WORK_CHOICES,
    distance_km,
)


# ==========================================
# GOOGLE MAPS BOOKING LOCATION LINK
# ==========================================

def get_booking_map_link(booking):
    if booking.latitude is not None and booking.longitude is not None:
        return (
            "https://www.google.com/maps/search/?api=1&query="
            f"{booking.latitude},{booking.longitude}"
        )

    return None


# ==========================================
# SEND NEW BOOKING EMAIL TO ADMIN ONLY
# ==========================================

def send_booking_email(booking, request):

    provider_name = (
        booking.provider.user.username
        if booking.provider else "Not assigned yet"
    )

    map_link = get_booking_map_link(booking)

    # Secure signed action tokens
    accept_token = signing.dumps(
        {"booking_id": booking.id, "action": "accept"},
        salt="village-connect-email-action"
    )

    reject_token = signing.dumps(
        {"booking_id": booking.id, "action": "reject"},
        salt="village-connect-email-action"
    )

    accept_url = request.build_absolute_uri(
        reverse(
            "admin_email_booking_action",
            kwargs={"token": accept_token}
        )
    )

    reject_url = request.build_absolute_uri(
        reverse(
            "admin_email_booking_action",
            kwargs={"token": reject_token}
        )
    )

    subject = f"New Village Connect Booking - {booking.order_id}"

    customer_name = (
        booking.customer.get_full_name()
        or booking.customer.username
    )

    # Plain-text fallback
    text_message = f"""
NEW VILLAGE CONNECT BOOKING

Booking ID: {booking.order_id}

CUSTOMER DETAILS
Name: {customer_name}
Username: {booking.customer.username}
Phone: {booking.phone}

SERVICE DETAILS
Service: {booking.get_service_type_display()}
Work: {booking.get_work_type_display()}
Description: {booking.details or "No additional details"}
Quantity: {booking.quantity}

LOCATION
Village: {booking.village}
Latitude: {booking.latitude}
Longitude: {booking.longitude}
Google Maps: {map_link or "Location not available"}

BOOKING SCHEDULE
Date: {booking.booking_date}
Start Time: {booking.start_time}
End Time: {booking.end_time}

PROVIDER
Provider: {provider_name}

STATUS
{booking.get_status_display()}

ACCEPT BOOKING:
{accept_url}

REJECT BOOKING:
{reject_url}

Links expire after 48 hours.
Admin login is required.
"""

    # Escape dynamic values for HTML
    e = escape

    html_message = f"""
    <html>
    <body style="font-family:Arial,sans-serif;
                 background:#f4f6f8;padding:20px;">

      <div style="max-width:600px;margin:auto;background:white;
                  padding:25px;border-radius:12px;">

        <h2 style="color:#176b45;text-align:center;">
            Village Connect
        </h2>

        <h3>New Booking Request</h3>

        <p><b>Booking ID:</b> {e(booking.order_id)}</p>

        <hr>

        <h3>Customer Details</h3>
        <p>
            <b>Name:</b> {e(customer_name)}<br>
            <b>Username:</b> {e(booking.customer.username)}<br>
            <b>Phone:</b> {e(booking.phone)}
        </p>

        <h3>Service Details</h3>
        <p>
            <b>Service:</b> {e(booking.get_service_type_display())}<br>
            <b>Work:</b> {e(booking.get_work_type_display())}<br>
            <b>Description:</b> {e(booking.details or "No additional details")}<br>
            <b>Quantity:</b> {e(booking.quantity)}
        </p>

        <h3>Location</h3>
        <p>
            <b>Village:</b> {e(booking.village)}<br>
            <b>Latitude:</b> {e(str(booking.latitude))}<br>
            <b>Longitude:</b> {e(str(booking.longitude))}
        </p>

        {
            f'''
            <p>
                <a href="{e(map_link)}"
                   style="color:#2563eb;font-weight:bold;">
                    View Customer Location on Google Maps
                </a>
            </p>
            '''
            if map_link else
            '<p>Customer map location is not available.</p>'
        }

        <h3>Booking Schedule</h3>
        <p>
            <b>Date:</b> {e(str(booking.booking_date))}<br>
            <b>Start Time:</b> {e(str(booking.start_time))}<br>
            <b>End Time:</b> {e(str(booking.end_time))}
        </p>

        <h3>Provider</h3>
        <p>{e(provider_name)}</p>

        <h3>Current Status</h3>
        <p><b>{e(booking.get_status_display())}</b></p>

        <hr style="margin-top:30px;">

        <h3 style="text-align:center;color:#333;">
            Admin Booking Actions
        </h3>

        <!-- BUTTONS AT THE BOTTOM -->

        <div style="text-align:center;margin:25px 0;">

            <a href="{e(accept_url)}"
               style="display:inline-block;
                      background:#198754;color:white;
                      padding:15px 28px;
                      text-decoration:none;
                      border-radius:8px;
                      font-weight:bold;margin:8px;">
                ACCEPT BOOKING
            </a>

            <a href="{e(reject_url)}"
               style="display:inline-block;
                      background:#dc3545;color:white;
                      padding:15px 28px;
                      text-decoration:none;
                      border-radius:8px;
                      font-weight:bold;margin:8px;">
                REJECT BOOKING
            </a>

        </div>

        <p style="text-align:center;color:#777;font-size:12px;">
            Links expire after 48 hours.
            Admin login is required.
        </p>

        <hr>

        <p style="text-align:center;color:#777;">
            Village Connect Admin Notification
        </p>

      </div>
    </body>
    </html>
    """

    # ADMIN EMAIL ONLY
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=["Knani1499@gmail.com"],
    )

    email.attach_alternative(html_message, "text/html")
    email.send(fail_silently=False)


# ==========================================
# SEND BOOKING STATUS EMAIL TO ADMIN ONLY
# ==========================================

def send_booking_status_email(booking):

    provider_name = (
        booking.provider.user.username
        if booking.provider else "Not assigned yet"
    )

    map_link = get_booking_map_link(booking)

    subject = (
        f"Village Connect - Booking {booking.order_id} "
        f"{booking.get_status_display()}"
    )

    message = f"""
VILLAGE CONNECT BOOKING UPDATE

Booking ID: {booking.order_id}

CUSTOMER DETAILS
Customer: {booking.customer.username}
Phone: {booking.phone}

SERVICE DETAILS
Service: {booking.get_service_type_display()}
Work: {booking.get_work_type_display()}
Description: {booking.details or "No additional details"}
Quantity: {booking.quantity}

LOCATION
Village: {booking.village}
Latitude: {booking.latitude}
Longitude: {booking.longitude}

LOCATION MAP
{map_link or "Customer location not available"}

BOOKING SCHEDULE
Date: {booking.booking_date}
Start Time: {booking.start_time}
End Time: {booking.end_time}

PROVIDER
Provider: {provider_name}

CURRENT STATUS
{booking.get_status_display()}

Village Connect Admin Notification
"""

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        ["Knani1499@gmail.com"],
        fail_silently=False,
    )


# ==========================================
# HOME PAGE
# ==========================================

def home(request):

    service_cards = [
        ("coolie", "👩‍🌾", "Coolie Workers", "Rice Natu, Kalupu and harvesting and Pathi Natu,Mirchi Natu.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRh7tDe8PVoSeR_VCDDWI5GsZE5yKLULlGFc5do1PbAeQ&s=10"),
        ("tractor", "🚜", "Tractor Services", "Ploughing, rotavator and trolley work.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRiTW2GtNh5AXZn0NVQg1TiVeuyl1tIVCSpw_xKKdFBlXVNr_BX796iDPQ&s=10"),
        ("jcb", "🏗️", "JCB Services", "Digging, levelling and excavation.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTR5JWCmR89xuy6zXeCObGatTzm2kzuskEbTl2nJkgTSQp1hOANKBhUH5os&s=10"),
        ("animal_doctor", "🐄", "Animal Doctor", "Care for cows, buffaloes, goats and sheep.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRF8lqkqVHviODc0zHPHooNrLeZF6-lnY2E2s9mcXuDO0-9mXsXFQJ2rCY&s=10"),
        ("electrician", "⚡", "Electrician", "House wiring, motor and pump repairs.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRHh5CmBPaToNFFe5luZQCM7dPXrZFo38E5amKZY4jZLGEC6r85kfSjPUF8&s=10"),
        ("transport", "🚚", "Transport Services", "Goat, sheep and agricultural goods transport.", "https://daijiworld.ap-south-1.linodeobjects.com/Linode/images3/allwyn_020623_cwtrsp.jpg"),
        ("milk", "🥛", "Milk Orders", "Fresh cow or buffalo milk orders.", "https://img.magnific.com/premium-photo/there-is-man-standing-front-herd-cows-generative-ai_1034459-82590.jpg?semt=ais_hybrid&w=740&q=80"),
        ("plumber", "🔧", "Plumber", "Tap, pipe and bathroom repairs.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQNlNM2w5bAdXGOo2ILT9dwB3BN2UtYoG2xvPC88md3yg&s=10"),
        ("carpenter", "🪚", "Carpenter", "Door, window and furniture repairs.", "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwOYFTEy4EPMtmbPmX4MxEThqxodeGsL1QEH81Q1gTV68T9NtKJjLakgI&s=10"),
        ("bike_mechanic", "🏍️", "Bike Mechanic", "Breakdown, puncture and bike servicing.", "https://static.vecteezy.com/system/resources/thumbnails/074/237/071/small/smiling-motorcycle-mechanic-performing-maintenance-on-chain-drive-in-auto-repair-shop-photo.jpg"),
    ]

    return render(request, "services/home.html", {
        "village_name": settings.MAIN_VILLAGE_NAME,
        "radius": settings.SERVICE_RADIUS_KM,
        "service_cards": service_cards,
    })


# ==========================================
# CUSTOMER REGISTRATION
# ==========================================

def register(request):

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                "Account created. Welcome to Village Connect!"
            )

            return redirect("dashboard")

    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {
        "form": form
    })


# ==========================================
# CUSTOMER DASHBOARD
# ==========================================

@login_required
def dashboard(request):

    bookings = Booking.objects.filter(
        customer=request.user
    ).order_by("-created_at")

    profile = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    return render(request, "services/dashboard.html", {
        "bookings": bookings,
        "profile": profile,
    })


# ==========================================
# PROVIDER REGISTRATION
# ==========================================

@login_required
def provider_register(request):

    existing = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if request.method == "POST":
        form = ProviderForm(
            request.POST,
            instance=existing
        )

        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()

            messages.success(
                request,
                "Your provider profile is saved."
            )

            return redirect("dashboard")

    else:
        form = ProviderForm(instance=existing)

    return render(request, "services/provider_form.html", {
        "form": form
    })


# ==========================================
# BOOK SERVICE + ADMIN EMAIL
# ==========================================

@login_required
def book_service(request, service_type=None):

    if service_type and service_type not in dict(SERVICE_CHOICES):
        return redirect("home")

    if request.method == "POST":

        form = BookingForm(
            request.POST,
            service_type=service_type
        )

        if form.is_valid():

            booking = form.save(commit=False)
            booking.customer = request.user

            candidates = ProviderProfile.objects.filter(
                service_type=booking.service_type,
                is_active=True
            )

            nearest = None
            nearest_distance = None

            for provider in candidates:

                km = distance_km(
                    booking.latitude,
                    booking.longitude,
                    provider.latitude,
                    provider.longitude
                )

                if (
                    km <= settings.SERVICE_RADIUS_KM
                    and (
                        nearest_distance is None
                        or km < nearest_distance
                    )
                ):
                    nearest = provider
                    nearest_distance = km

            if nearest:
                booking.provider = nearest

                if (
                    booking.start_time < nearest.available_from
                    or booking.end_time > nearest.available_to
                ):
                    messages.warning(
                        request,
                        "The nearest provider's working hours may not cover this slot. Booking sent for confirmation."
                    )

            booking.save()

            BookingStatusLog.objects.create(
                booking=booking,
                status=booking.status,
                note="Booking request created",
                updated_by=request.user
            )

            try:
                send_booking_email(booking, request)

                messages.success(
                    request,
                    "Booking placed successfully. Admin email notification sent."
                )

            except Exception as e:
                print("BOOKING EMAIL ERROR:", e)

                messages.warning(
                    request,
                    "Booking saved successfully, but admin email notification could not be sent."
                )

            if not nearest:
                messages.warning(
                    request,
                    "No matching provider found within 20 KM. Admin can assign one."
                )
            else:
                messages.info(
                    request,
                    f"Nearest provider assigned: {nearest.user.username}."
                )

            return redirect(
                "booking_detail",
                order_id=booking.order_id
            )

    else:
        form = BookingForm(service_type=service_type)

    selected_service = (
        dict(SERVICE_CHOICES).get(service_type)
        if service_type else None
    )

    return render(request, "services/booking_form.html", {
        "form": form,
        "radius": settings.SERVICE_RADIUS_KM,
        "selected_service": selected_service,
        "service_work_choices": SERVICE_WORK_CHOICES.get(
            service_type, []
        ),
        "settings_latitude": settings.MAIN_VILLAGE_LATITUDE,
        "settings_longitude": settings.MAIN_VILLAGE_LONGITUDE,
        "google_maps_api_key": settings.GOOGLE_MAPS_API_KEY,
    })


# ==========================================
# BOOKING DETAILS
# ==========================================

@login_required
def booking_detail(request, order_id):

    booking = get_object_or_404(
        Booking,
        order_id=order_id
    )

    if (
        booking.customer != request.user
        and (
            not hasattr(request.user, "providerprofile")
            or booking.provider_id != request.user.providerprofile.id
        )
        and not request.user.is_staff
    ):
        return HttpResponseForbidden(
            "You cannot view this booking."
        )

    return render(request, "services/booking_detail.html", {
        "booking": booking,
        "status_logs": booking.status_logs.select_related(
            "updated_by"
        ),
        "google_maps_api_key": settings.GOOGLE_MAPS_API_KEY,
    })


# ==========================================
# PROVIDER ORDERS
# ==========================================

@login_required
def provider_orders(request):

    profile = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if not profile:
        messages.info(
            request,
            "Register as a provider to view service requests."
        )
        return redirect("provider_register")

    bookings = profile.bookings.exclude(
        status__in=["cancelled"]
    ).select_related(
        "customer"
    ).order_by(
        "booking_date",
        "start_time"
    )

    stats = {
        "pending_count": bookings.filter(status="pending").count(),
        "accepted_count": bookings.filter(status="accepted").count(),
        "active_count": bookings.filter(status="in_progress").count(),
        "completed_count": bookings.filter(status="completed").count(),
    }

    return render(request, "services/provider_orders.html", {
        "bookings": bookings,
        "stats": stats,
        "profile": profile,
    })


# ==========================================
# UPDATE BOOKING STATUS - PROVIDER
# ==========================================

@login_required
def update_booking(request, booking_id, action):

    profile = ProviderProfile.objects.filter(
        user=request.user
    ).first()

    if not profile:
        return HttpResponseForbidden("Provider account required.")

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        provider=profile
    )

    allowed = {
        "accept": "accepted",
        "reject": "rejected",
        "start": "in_progress",
        "complete": "completed",
    }

    if request.method != "POST" or action not in allowed:
        return HttpResponseForbidden("Invalid action.")

    transitions = {
        "pending": {"accept", "reject"},
        "accepted": {"start"},
        "in_progress": {"complete"},
    }

    if action not in transitions.get(booking.status, set()):
        messages.error(
            request,
            "This booking cannot be changed from its current status."
        )
        return redirect("provider_orders")

    booking.status = allowed[action]
    booking.save(update_fields=["status"])

    BookingStatusLog.objects.create(
        booking=booking,
        status=booking.status,
        note=(
            f"Provider changed booking status to "
            f"{booking.get_status_display()}"
        ),
        updated_by=request.user
    )

    try:
        send_booking_status_email(booking)

        messages.success(
            request,
            "Booking updated and admin email notification sent."
        )

    except Exception as e:
        print("STATUS EMAIL ERROR:", e)

        messages.warning(
            request,
            "Booking updated, but email notification failed."
        )

    return redirect("provider_orders")


# ==========================================
# CANCEL BOOKING
# ==========================================

@login_required
def cancel_booking(request, order_id):

    if request.method != "POST":
        return HttpResponseForbidden("Invalid request method.")

    booking = get_object_or_404(
        Booking,
        order_id=order_id,
        customer=request.user
    )

    if booking.status != "pending":

        messages.error(
            request,
            "Only pending bookings can be cancelled. Contact the provider if it has already been accepted."
        )

    else:

        booking.status = "cancelled"
        booking.save(update_fields=["status"])

        BookingStatusLog.objects.create(
            booking=booking,
            status="cancelled",
            note="Cancelled by customer",
            updated_by=request.user
        )

        try:
            send_booking_status_email(booking)

            messages.success(
                request,
                "Booking cancelled and admin email notification sent."
            )

        except Exception as e:
            print("CANCELLATION EMAIL ERROR:", e)

            messages.warning(
                request,
                "Booking cancelled, but email notification failed."
            )

    return redirect(
        "booking_detail",
        order_id=booking.order_id
    )


# ==========================================
# CUSTOM ADMIN DASHBOARD
# ==========================================

@staff_member_required
def admin_dashboard(request):

    bookings = Booking.objects.select_related(
        "customer",
        "provider__user"
    ).order_by("-created_at")

    selected_status = request.GET.get("status", "")

    if selected_status:
        bookings = bookings.filter(status=selected_status)

    stats = {
        "total": Booking.objects.count(),
        "pending": Booking.objects.filter(status="pending").count(),
        "accepted": Booking.objects.filter(status="accepted").count(),
        "rejected": Booking.objects.filter(status="rejected").count(),
        "completed": Booking.objects.filter(status="completed").count(),
    }

    return render(request, "services/admin_dashboard.html", {
        "bookings": bookings,
        "stats": stats,
        "selected_status": selected_status,
    })


# ==========================================
# ADMIN ACCEPT / REJECT BOOKING
# ==========================================

@staff_member_required
def admin_update_booking(request, booking_id, action):

    if request.method != "POST":
        return HttpResponseForbidden("Invalid request method.")

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    allowed_actions = {
        "accept": "accepted",
        "reject": "rejected",
    }

    if action not in allowed_actions:
        return HttpResponseForbidden("Invalid action.")

    if booking.status != "pending":
        messages.error(
            request,
            "Only pending bookings can be accepted or rejected."
        )
        return redirect("admin_dashboard")

    booking.status = allowed_actions[action]
    booking.save(update_fields=["status"])

    BookingStatusLog.objects.create(
        booking=booking,
        status=booking.status,
        note=(
            f"Admin changed booking status to "
            f"{booking.get_status_display()}"
        ),
        updated_by=request.user
    )

    try:
        send_booking_status_email(booking)

        messages.success(
            request,
            f"Booking {booking.order_id} "
            f"{booking.get_status_display().lower()}. "
            "Admin email notification sent."
        )

    except Exception as e:
        print("ADMIN BOOKING EMAIL ERROR:", e)

        messages.warning(
            request,
            "Booking status updated, but email notification failed."
        )

    return redirect("admin_dashboard")


# ==========================================
# ACCEPT / REJECT FROM ADMIN EMAIL
# ==========================================

@staff_member_required
def admin_email_booking_action(request, token):

    try:
        data = signing.loads(
            token,
            salt="village-connect-email-action",
            max_age=172800
        )

    except signing.BadSignature:
        messages.error(
            request,
            "This booking action link is invalid or expired."
        )
        return redirect("admin_dashboard")

    booking = get_object_or_404(
        Booking,
        id=data.get("booking_id")
    )

    action = data.get("action")

    allowed_actions = {
        "accept": "accepted",
        "reject": "rejected",
    }

    if action not in allowed_actions:
        messages.error(
            request,
            "Invalid booking action."
        )
        return redirect("admin_dashboard")

    if booking.status != "pending":
        messages.warning(
            request,
            "This booking has already been processed."
        )
        return redirect("admin_dashboard")

    booking.status = allowed_actions[action]
    booking.save(update_fields=["status"])

    BookingStatusLog.objects.create(
        booking=booking,
        status=booking.status,
        note=(
            f"Admin changed booking status to "
            f"{booking.get_status_display()} through email"
        ),
        updated_by=request.user
    )

    try:
        send_booking_status_email(booking)
    except Exception as e:
        print("EMAIL ACTION STATUS ERROR:", e)

    messages.success(
        request,
        f"Booking {booking.order_id} has been "
        f"{booking.get_status_display().lower()}."
    )

    return redirect("admin_dashboard")