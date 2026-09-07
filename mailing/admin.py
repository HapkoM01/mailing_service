from django.contrib import admin
from .models import Client, Message, Mailing, MailingAttempt


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    """Настройка отображения клиентов в админке"""
    list_display = ('id', 'email', 'full_name', 'owner', 'created_at')
    list_filter = ('owner', 'created_at')
    search_fields = ('email', 'full_name', 'comment')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Настройка отображения сообщений в админке"""
    list_display = ('id', 'subject', 'owner', 'created_at')
    list_filter = ('owner', 'created_at')
    search_fields = ('subject', 'body')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    """Настройка отображения рассылок в админке"""
    list_display = ('id', 'message', 'status', 'is_active', 'start_time', 'end_time', 'owner')
    list_filter = ('status', 'is_active', 'owner')
    search_fields = ('message__subject',)
    readonly_fields = ('created_at', 'updated_at')
    filter_horizontal = ('recipients',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('message', 'recipients', 'owner')
        }),
        ('Время', {
            'fields': ('start_time', 'end_time')
        }),
        ('Статус', {
            'fields': ('status', 'is_active')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    """Настройка отображения попыток отправки в админке"""
    list_display = ('id', 'mailing', 'client', 'status', 'attempt_time')
    list_filter = ('status', 'attempt_time')
    search_fields = ('mailing__message__subject', 'client__email')
    readonly_fields = ('attempt_time',)


__all__ = ['ClientAdmin', 'MessageAdmin', 'MailingAdmin', 'MailingAttemptAdmin']
