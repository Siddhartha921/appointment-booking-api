
from datetime import datetime

from django.db.models import Q, Count
from django.utils import timezone

from rest_framework import generics, viewsets, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Service, Appointment
from .serializers import (
    RegisterSerializer,
    ServiceSerializer,
    AppointmentSerializer,
)
from .permissions import (
    IsProviderOwnerOrReadOnly,
    IsAppointmentParticipant,
)


# ==========================================
# USER REGISTRATION
# ==========================================

class RegisterView(generics.CreateAPIView):

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# ==========================================
# SERVICE API
# ==========================================

class ServiceViewSet(viewsets.ModelViewSet):

    serializer_class = ServiceSerializer

    permission_classes = [
        IsAuthenticated,
        IsProviderOwnerOrReadOnly,
    ]

    filterset_fields = [
        "is_active",
        "duration",
    ]

    search_fields = [
        "name",
        "description",
        "provider__username",
    ]

    ordering_fields = [
        "name",
        "price",
        "duration",
        "created_at",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):

        return Service.objects.filter(
            is_active=True
        ).select_related("provider")

    def perform_create(self, serializer):

        serializer.save(
            provider=self.request.user
        )


# ==========================================
# APPOINTMENT API
# ==========================================

class AppointmentViewSet(viewsets.ModelViewSet):

    serializer_class = AppointmentSerializer

    permission_classes = [
        IsAuthenticated,
        IsAppointmentParticipant,
    ]

    filterset_fields = [
        "status",
        "appointment_date",
        "service",
    ]

    search_fields = [
        "service__name",
        "customer__username",
        "notes",
    ]

    ordering_fields = [
        "appointment_date",
        "start_time",
        "created_at",
    ]

    ordering = [
        "-appointment_date",
        "-start_time",
    ]

    def get_queryset(self):

        user = self.request.user

        return Appointment.objects.filter(
            Q(customer=user) |
            Q(service__provider=user)
        ).select_related(
            "customer",
            "service",
            "service__provider"
        )

    def perform_create(self, serializer):

        service = serializer.validated_data["service"]

        appointment_date = serializer.validated_data[
            "appointment_date"
        ]

        start_time = serializer.validated_data[
            "start_time"
        ]

        end_time = serializer.validated_data[
            "end_time"
        ]

        # Check whether the service is active
        if not service.is_active:
            raise ValidationError(
                "This service is currently unavailable."
            )

        # Prevent providers from booking their own services
        if service.provider == self.request.user:
            raise ValidationError(
                "You cannot book your own service."
            )

        # Combine appointment date and start time
        start_datetime = timezone.make_aware(
            datetime.combine(
                appointment_date,
                start_time
            ),
            timezone.get_current_timezone()
        )

        # Check whether appointment is in the future
        if start_datetime <= timezone.now():
            raise ValidationError(
                "Appointments must be booked for a future time."
            )

        # Check for overlapping appointments
        overlapping = Appointment.objects.filter(
            service__provider=service.provider,
            appointment_date=appointment_date,
            start_time__lt=end_time,
            end_time__gt=start_time,
            status__in=[
                Appointment.Status.PENDING,
                Appointment.Status.CONFIRMED,
            ],
        )

        if overlapping.exists():
            raise ValidationError(
                "This time slot is already booked."
            )

        # Automatically assign the logged-in customer
        serializer.save(customer=self.request.user)

    # ======================================
    # CONFIRM APPOINTMENT
    # ======================================

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
    )
    def confirm(self, request, pk=None):

        appointment = self.get_object()

        if appointment.service.provider != request.user:
            return Response(
                {"detail": "Only the provider can confirm this appointment."},
                status=status.HTTP_403_FORBIDDEN
            )

        if appointment.status != Appointment.Status.PENDING:
            return Response(
                {"detail": "Only pending appointments can be confirmed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = Appointment.Status.CONFIRMED
        appointment.save(update_fields=["status"])

        return Response({
            "message": "Appointment confirmed successfully.",
            "status": appointment.status
        })

    # ======================================
    # REJECT APPOINTMENT
    # ======================================

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
    )
    def reject(self, request, pk=None):

        appointment = self.get_object()

        if appointment.service.provider != request.user:
            return Response(
                {"detail": "Only the provider can reject this appointment."},
                status=status.HTTP_403_FORBIDDEN
            )

        if appointment.status != Appointment.Status.PENDING:
            return Response(
                {"detail": "Only pending appointments can be rejected."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = Appointment.Status.REJECTED
        appointment.save(update_fields=["status"])

        return Response({
            "message": "Appointment rejected successfully.",
            "status": appointment.status
        })

    # ======================================
    # CANCEL APPOINTMENT
    # ======================================

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
    )
    def cancel(self, request, pk=None):

        appointment = self.get_object()

        if appointment.customer != request.user:
            return Response(
                {"detail": "Only the customer can cancel this appointment."},
                status=status.HTTP_403_FORBIDDEN
            )

        if appointment.status not in [
            Appointment.Status.PENDING,
            Appointment.Status.CONFIRMED,
        ]:
            return Response(
                {"detail": "This appointment cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment_datetime = timezone.make_aware(
            datetime.combine(
                appointment.appointment_date,
                appointment.start_time
            ),
            timezone.get_current_timezone()
        )

        if appointment_datetime <= timezone.now():
            return Response(
                {"detail": "Past or started appointments cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status"])

        return Response({
            "message": "Appointment cancelled successfully.",
            "status": appointment.status
        })

    # ======================================
    # COMPLETE APPOINTMENT
    # ======================================

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
    )
    def complete(self, request, pk=None):

        appointment = self.get_object()

        if appointment.service.provider != request.user:
            return Response(
                {"detail": "Only the provider can complete this appointment."},
                status=status.HTTP_403_FORBIDDEN
            )

        if appointment.status != Appointment.Status.CONFIRMED:
            return Response(
                {"detail": "Only confirmed appointments can be completed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment_datetime = timezone.make_aware(
            datetime.combine(
                appointment.appointment_date,
                appointment.end_time
            ),
            timezone.get_current_timezone()
        )

        if appointment_datetime > timezone.now():
            return Response(
                {"detail": "You cannot complete an appointment before its end time."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = Appointment.Status.COMPLETED
        appointment.save(update_fields=["status"])

        return Response({
            "message": "Appointment completed successfully.",
            "status": appointment.status
        })

    # ======================================
    # APPOINTMENT DASHBOARD SUMMARY
    # ======================================

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAuthenticated],
        url_path="summary"
    )
    def summary(self, request):

        user = request.user

        appointments = Appointment.objects.filter(
            Q(customer=user) |
            Q(service__provider=user)
        )

        summary = appointments.aggregate(
            total_appointments=Count("id"),

            pending=Count(
                "id",
                filter=Q(status=Appointment.Status.PENDING)
            ),

            confirmed=Count(
                "id",
                filter=Q(status=Appointment.Status.CONFIRMED)
            ),

            completed=Count(
                "id",
                filter=Q(status=Appointment.Status.COMPLETED)
            ),

            cancelled=Count(
                "id",
                filter=Q(status=Appointment.Status.CANCELLED)
            ),

            rejected=Count(
                "id",
                filter=Q(status=Appointment.Status.REJECTED)
            ),
        )

        return Response(summary)
