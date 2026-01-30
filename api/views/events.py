from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema

from api.models import Ticket, Event, Booking, Category
from api.serializers import TicketSerializer, EventSerializer, BookingSerializer, CategorySerializer
from api.permissions import IsEventOwner, IsRegistered, IsOwner, IsBookingOwner


@extend_schema(tags=["Categories"])
class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser, ]


@extend_schema(tags=["Events"])             
class EventViewSet(ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [AllowAny, ]

    def get_permissions(self):
        if self.action == 'create':
            self.permission_classes = [IsRegistered, ]
        elif self.action in ['update', 'partial_update', 'destroy']:
            self.permission_classes = [IsRegistered, IsOwner]
        else:
            self.permission_classes = [AllowAny, ]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    filter_backends = [SearchFilter, DjangoFilterBackend]
    search_fields = ["title", "description"]      
    filterset_fields = ["category"]  
    
    @action(detail=False, methods=["get"], permission_classes=[IsRegistered])
    def my(self, request):
        qs = Event.objects.filter(user=request.user)
        return Response(EventSerializer(qs, many=True).data)


@extend_schema(tags=["Tickets"])
class TicketViewSet(ModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    permission_classes = [AllowAny, ]

    def get_permissions(self):
        if self.action == 'create':
            self.permission_classes = [IsRegistered, ]
        elif self.action in ['update', 'partial_update', 'destroy']:
            self.permission_classes = [IsRegistered, IsEventOwner]
        else:
            self.permission_classes = [AllowAny, ]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=False, methods=["get"], permission_classes=[IsRegistered])
    def my(self, request):
        tickets = Ticket.objects.filter(event__user=request.user).distinct()
        return Response(TicketSerializer(tickets, many=True).data)


@extend_schema(tags=["Bookings"])    
class BookingViewSet(ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsRegistered, ]

    def get_permissions(self):
        if self.action == 'create':
            self.permission_classes = [IsRegistered, ]
        if self.action in ['update', 'partial_update', 'destroy']:
            self.permission_classes = [IsRegistered, IsBookingOwner]
        else:
            self.permission_classes = [IsRegistered, ]
        return super().get_permissions()
    
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


