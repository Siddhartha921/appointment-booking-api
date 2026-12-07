
from datetime import time, timedelta

from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from bookings.models import UserProfile, Service, Appointment


class AppointmentAPITests(APITestCase):

    def setUp(self):

        # Create provider
        self.provider = User.objects.create_user(
            username="testprovider",
            email="provider@example.com",
            password="TestPass123"
        )

        UserProfile.objects.create(
            user=self.provider,
            role=UserProfile.Role.PROVIDER
        )

        # Create customer
        self.customer = User.objects.create_user(
            username="testcustomer",
            email="customer@example.com",
            password="TestPass123"
        )

        UserProfile.objects.create(
            user=self.customer,
            role=UserProfile.Role.CUSTOMER
        )

        # Create service
        self.service = Service.objects.create(
            provider=self.provider,
            name="Haircut",
            description="Regular haircut service",
            duration=30,
            price=200,
            is_active=True
        )

        # Future appointment date
        self.future_date = (
            timezone.localdate() + timedelta(days=5)
        )

        # Authenticate as customer
        self.client.force_authenticate(
            user=self.customer
        )

    # ======================================
    # USER REGISTRATION TESTS
    # ======================================

    def test_user_registration(self):

        response = self.client.post(
            "/api/register/",
            {
                "username": "newcustomer",
                "email": "new@example.com",
                "password": "TestPass123",
                "role": "customer"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            User.objects.filter(
                username="newcustomer"
            ).exists()
        )

    def test_duplicate_username_registration(self):

        response = self.client.post(
            "/api/register/",
            {
                "username": "testcustomer",
                "email": "another@example.com",
                "password": "TestPass123",
                "role": "customer"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # ======================================
    # AUTHENTICATION TESTS
    # ======================================

    def test_unauthenticated_service_access(self):

        self.client.force_authenticate(user=None)

        response = self.client.get(
            "/api/services/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_jwt_login(self):

        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/token/",
            {
                "username": "testcustomer",
                "password": "TestPass123"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    # ======================================
    # SERVICE TESTS
    # ======================================

    def test_service_listing(self):

        response = self.client.get(
            "/api/services/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_customer_cannot_create_service(self):

        response = self.client.post(
            "/api/services/",
            {
                "name": "New Service",
                "description": "Test service",
                "duration": 30,
                "price": 300
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # ======================================
    # APPOINTMENT TESTS
    # ======================================

    def test_customer_can_book_appointment(self):

        response = self.client.post(
            "/api/appointments/",
            {
                "service": self.service.id,
                "appointment_date": self.future_date.isoformat(),
                "start_time": "10:00:00",
                "notes": "First appointment"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Appointment.objects.filter(
                customer=self.customer,
                service=self.service
            ).exists()
        )

    def test_overlapping_appointment_rejected(self):

        Appointment.objects.create(
            service=self.service,
            customer=self.customer,
            appointment_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(10, 30),
            status=Appointment.Status.PENDING
        )

        response = self.client.post(
            "/api/appointments/",
            {
                "service": self.service.id,
                "appointment_date": self.future_date.isoformat(),
                "start_time": "10:15:00",
                "notes": "Overlapping appointment"
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # ======================================
    # DASHBOARD TEST
    # ======================================

    def test_appointment_dashboard_summary(self):

        Appointment.objects.create(
            service=self.service,
            customer=self.customer,
            appointment_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(10, 30),
            status=Appointment.Status.PENDING
        )

        response = self.client.get(
            "/api/appointments/summary/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["total_appointments"],
            1
        )

        self.assertEqual(
            response.data["pending"],
            1
        )
