from django.contrib import admin
from .models import Booking, BookingStatusLog, ProviderProfile

@admin.register(ProviderProfile)
class ProviderProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "service_type", "village", "phone", "is_active")
    list_filter = ("service_type", "is_active", "village")
    search_fields = ("user__username", "phone", "village")

class BookingStatusLogInline(admin.TabularInline):
    model = BookingStatusLog
    extra = 0
    readonly_fields = ("status", "note", "updated_by", "created_at")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("order_id", "service_type", "customer", "provider", "booking_date", "status")
    list_filter = ("service_type", "status", "booking_date")
    search_fields = ("order_id", "customer__username", "phone", "village")
    inlines = [BookingStatusLogInline]

@admin.register(BookingStatusLog)
class BookingStatusLogAdmin(admin.ModelAdmin):
    list_display = ("booking", "status", "note", "updated_by", "created_at")
    list_filter = ("status", "created_at")
