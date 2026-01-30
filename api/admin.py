from django.contrib import admin
from api.models import User, UserVerification, Category, Ticket, Booking, Event
# Register your models here.

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'username', 'status', 'is_staff', 'is_active')
    search_fields = ('email', 'username')
    list_filter = ('status', 'is_staff', 'status')
    list_display_links = ('id', 'email', 'username')

@admin.register(UserVerification)
class UserVerificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'code', 'created_at', 'expired_at')
    search_fields = ('user__email', 'code')
    list_filter = ('created_at',)


admin.site.register([Category, Event, Ticket, Booking])