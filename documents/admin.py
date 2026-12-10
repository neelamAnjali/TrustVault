
from django.contrib import admin
from .models import Document, DocumentShare, AuditLog


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'uploaded_at')
    search_fields = ('title', 'owner__username')


@admin.register(DocumentShare)
class DocumentShareAdmin(admin.ModelAdmin):
    list_display = (
        'document',
        'shared_with',
        'permission',
        'is_active',
        'shared_at'
    )
    list_filter = ('permission', 'is_active')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        'actor',
        'document',
        'action',
        'created_at',
        'event_hash'
    )

    list_filter = ('action', 'created_at')
    search_fields = (
        'actor__username',
        'document__title',
        'action'
    )

    readonly_fields = (
        'actor',
        'document',
        'action',
        'details',
        'created_at',
        'previous_hash',
        'event_hash'
    )
