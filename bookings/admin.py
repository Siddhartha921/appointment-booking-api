
from django.contrib import admin

from .models import Service, Appointment


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "provider",
        "duration",
        "price",
        "is_active",
        "created_at",
    )

    list_filter = ("is_active", "created_at")
    search_fields = ("name", "provider__username")
    ordering = ("-created_at",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "service",
        "customer",
        "appointment_date",
        "start_time",
        "end_time",
        "status",
    )

    list_filter = ("status", "appointment_date")
    search_fields = (
        "service__name",
        "customer__username",
    )
    ordering = ("-appointment_date", "-start_time")
