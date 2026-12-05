from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("provider/register/", views.provider_register, name="provider_register"),
    path("book/", views.book_service, name="book_service"),
    path("book/<str:service_type>/", views.book_service, name="book_service_type"),
    path("booking/<str:order_id>/", views.booking_detail, name="booking_detail"),
    path("provider/orders/", views.provider_orders, name="provider_orders"),
    path("provider/orders/<int:booking_id>/<str:action>/", views.update_booking, name="update_booking"),
    path("booking/<str:order_id>/cancel/", views.cancel_booking, name="cancel_booking"),
]
