
from datetime import datetime, timedelta

from django.contrib.auth.models import User

from rest_framework import serializers

from .models import (
    UserProfile,
    Service,
    Appointment,
)


# ==========================================
# USER REGISTRATION SERIALIZER
# ==========================================

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    role = serializers.ChoiceField(
        choices=UserProfile.Role.choices,
        default=UserProfile.Role.CUSTOMER
    )

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "password",
            "role",
        ]

        read_only_fields = ["id"]

    def validate_role(self, value):

        if value != UserProfile.Role.CUSTOMER:
            raise serializers.ValidationError(
                "Public registration is only available for customers."
            )

        return value

    def create(self, validated_data):

        role = validated_data.pop("role")

        user = User.objects.create_user(
            **validated_data
        )

        UserProfile.objects.create(
            user=user,
            role=role
        )

        return user


# ==========================================
# SERVICE SERIALIZER
# ==========================================

class ServiceSerializer(serializers.ModelSerializer):

    provider_username = serializers.CharField(
        source="provider.username",
        read_only=True
    )

    class Meta:
        model = Service

        fields = [
            "id",
            "name",
            "description",
            "duration",
            "price",
            "provider",
            "provider_username",
            "is_active",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "provider",
            "created_at",
        ]

    def validate_duration(self, value):

        if value <= 0:
            raise serializers.ValidationError(
                "Service duration must be greater than zero."
            )

        return value

    def validate_price(self, value):

        if value < 0:
            raise serializers.ValidationError(
                "Service price cannot be negative."
            )

        return value


# ==========================================
# APPOINTMENT SERIALIZER
# ==========================================

class AppointmentSerializer(serializers.ModelSerializer):

    service_name = serializers.CharField(
        source="service.name",
        read_only=True
    )

    customer_username = serializers.CharField(
        source="customer.username",
        read_only=True
    )

    class Meta:
        model = Appointment

        fields = [
            "id",
            "service",
            "service_name",
            "customer",
            "customer_username",
            "appointment_date",
            "start_time",
            "end_time",
            "status",
            "notes",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "customer",
            "end_time",
            "status",
            "created_at",
        ]

    def validate(self, attrs):

        service = attrs.get(
            "service",
            getattr(self.instance, "service", None)
        )

        appointment_date = attrs.get(
            "appointment_date",
            getattr(self.instance, "appointment_date", None)
        )

        start_time = attrs.get(
            "start_time",
            getattr(self.instance, "start_time", None)
        )

        if service is None:
            raise serializers.ValidationError(
                "A service must be selected."
            )

        if appointment_date is None or start_time is None:
            raise serializers.ValidationError(
                "Appointment date and start time are required."
            )

        if not service.is_active:
            raise serializers.ValidationError(
                "This service is currently unavailable."
            )

        start_datetime = datetime.combine(
            appointment_date,
            start_time
        )

        end_datetime = (
            start_datetime
            + timedelta(minutes=service.duration)
        )

        attrs["end_time"] = end_datetime.time()

        return attrs
