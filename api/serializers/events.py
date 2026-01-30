from rest_framework import serializers
from django.db import transaction

from api.serializers.user import UserSerializer
from api.models import Event, Ticket, Booking, Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class EventShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "title", "description", "date", "category", "user"]


class TicketShortSerializer(serializers.ModelSerializer):
    event = EventShortSerializer(read_only=True)

    class Meta:
        model = Ticket
        fields = ["id", "price", "quantity", "event"]


class EventSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)  
    category_id = serializers.PrimaryKeyRelatedField(source="category",queryset=Category.objects.all(),write_only=True)  

    tickets = TicketShortSerializer(many=True, read_only=True)  

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "date", "user",
            "category", "category_id",
            "tickets",
            "created_at",
        ]
        read_only_fields = ["user", "category", "tickets", "created_at"]


class TicketSerializer(serializers.ModelSerializer):
    event = EventShortSerializer(read_only=True) 
    event_id = serializers.PrimaryKeyRelatedField(
        source="event",
        queryset=Event.objects.all(),
        write_only=True
    )  

    class Meta:
        model = Ticket
        fields = ["id", "price", "quantity", "event", "event_id"]
        read_only_fields = ["event"]

    def validate(self, attrs):
        request = self.context["request"]
        event = attrs.get("event")  
        if event.user != request.user:
            raise serializers.ValidationError("You are not the owner of this event.")
        return attrs


class BookingSerializer(serializers.ModelSerializer):
    ticket = TicketShortSerializer(read_only=True)
    ticket_id = serializers.PrimaryKeyRelatedField(source="ticket",queryset=Ticket.objects.all(),write_only=True)
    quantity = serializers.IntegerField(min_value=1, required=True)

    class Meta:
        model = Booking
        fields = ["id", "ticket", "ticket_id", "user", "quantity", "booked_at"]
        read_only_fields = ["id", "ticket", "user", "booked_at"]

    def validate(self, attrs):
        request = self.context["request"]
        ticket = attrs["ticket"]
        qty = attrs["quantity"]


        if ticket.event.user_id == request.user.id:
            raise serializers.ValidationError("You can't book your own event tickets.")

        if ticket.quantity < qty:
            raise serializers.ValidationError(f"Only {ticket.quantity} tickets left.")

        return attrs

    
    #Shunchaki qiziqishga qilib ko'rdim
    @transaction.atomic
    def create(self, validated_data):
        request = self.context["request"]
        ticket = validated_data["ticket"]
        qty = validated_data["quantity"]

        locked_ticket = (
            Ticket.objects
            .select_for_update()
            .select_related("event", "event__user")
            .get(pk=ticket.pk)
        )

        if locked_ticket.event.user_id == request.user.id:
            raise serializers.ValidationError({"ticket_id": "You can't book your own event tickets."})

        if locked_ticket.quantity < qty:
            raise serializers.ValidationError({"quantity": f"Only {locked_ticket.quantity} tickets left."})

        locked_ticket.quantity -= qty
        locked_ticket.save(update_fields=["quantity"])

        booking = Booking.objects.create(
            user=request.user,
            ticket=locked_ticket,
            quantity=qty
        )
        return booking