from django.urls import path
from rest_framework.routers import DefaultRouter

from api.views.events import (
    EventViewSet,
    TicketViewSet,
    BookingViewSet,
    CategoryViewSet,
)
from api.views.user import (
    CodeVerificationAPIView, 
    SendCodeAPIView,
    ResendCodeAPIView,
    SignUpAPIView,
    LoginAPIView,
)

router = DefaultRouter()

router.register("categories", CategoryViewSet)
router.register("events", EventViewSet)
router.register("tickets", TicketViewSet)
router.register("bookings", BookingViewSet)


urlpatterns = [
    path('verify-code/', CodeVerificationAPIView.as_view()),
    path('send-code/', SendCodeAPIView.as_view()),
    path('resend-code/', ResendCodeAPIView.as_view()),
    path('sign-up/', SignUpAPIView.as_view()),
    path('login/', LoginAPIView.as_view()),
]
urlpatterns += router.urls