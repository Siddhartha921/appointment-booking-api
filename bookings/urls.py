
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    RegisterView,
    ServiceViewSet,
    AppointmentViewSet,
)


router = DefaultRouter()

router.register(
    "services",
    ServiceViewSet,
    basename="service"
)

router.register(
    "appointments",
    AppointmentViewSet,
    basename="appointment"
)


urlpatterns = [
    path(
        "register/",
        RegisterView.as_view(),
        name="register"
    ),

    path(
        "",
        include(router.urls)
    ),
]
