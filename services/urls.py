from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path("", views.home, name="home"),

    # CUSTOMER
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),

    # PROVIDER
    path(
        "provider/register/",
        views.provider_register,
        name="provider_register"
    ),

    # SERVICE BOOKING
    path("book/", views.book_service, name="book_service"),
    path(
        "book/<str:service_type>/",
        views.book_service,
        name="book_service_type"
    ),

    # BOOKING DETAILS
    path(
        "booking/<str:order_id>/",
        views.booking_detail,
        name="booking_detail"
    ),

    # CANCEL BOOKING
    path(
        "booking/<str:order_id>/cancel/",
        views.cancel_booking,
        name="cancel_booking"
    ),

    # PROVIDER ORDERS
    path(
        "provider/orders/",
        views.provider_orders,
        name="provider_orders"
    ),

    path(
        "provider/orders/<int:booking_id>/<str:action>/",
        views.update_booking,
        name="update_booking"
    ),

    # ADMIN DASHBOARD
    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),

    path(
        "admin-dashboard/booking/<int:booking_id>/<str:action>/",
        views.admin_update_booking,
        name="admin_update_booking"
    ),

    # ACCEPT / REJECT FROM ADMIN EMAIL
    path(
        "admin-email-action/<str:token>/",
        views.admin_email_booking_action,
        name="admin_email_booking_action"
    ),

]