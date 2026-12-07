from django.contrib import admin

# Register your models here.
from .models import Customer, ChatSession, ChatMessage

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = ('id', 'name', 'email', 'created_at')

    search_fields = ('name', 'email')

    list_filter = ('created_at',)


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):

    list_display = ('session_id', 'customer', 'created_at')

    search_fields = ('session_id', 'customer__name', 'customer__email')

    list_filter = ('created_at',)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):

    list_display = ('id', 'session', 'sender', 'created_at')

    search_fields = ('message',)

    list_filter = ('sender', 'created_at')
