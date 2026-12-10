
from django.db import models
from django.contrib.auth.models import User
import uuid
import os


def document_upload_path(instance, filename):
    extension = os.path.splitext(filename)[1]
    return f'private_documents/{uuid.uuid4()}{extension}'


class Document(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='documents'
    )

    title = models.CharField(max_length=255)

    file = models.FileField(
        upload_to=document_upload_path
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class DocumentShare(models.Model):

    class Permission(models.TextChoices):
        VIEW = 'VIEW', 'View Only'
        DOWNLOAD = 'DOWNLOAD', 'Download'

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='shares'
    )

    shared_with = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_document_shares'
    )

    permission = models.CharField(
        max_length=10,
        choices=Permission.choices
    )

    is_active = models.BooleanField(default=True)

    shared_at = models.DateTimeField(auto_now_add=True)

    revoked_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.document.title} shared with {self.shared_with.username}'

class AuditLog(models.Model):
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    document = models.ForeignKey(
        Document,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=50)

    details = models.JSONField(default=dict)

    created_at = models.DateTimeField(auto_now_add=True)

    previous_hash = models.CharField(
        max_length=64,
        default='0' * 64
    )

    event_hash = models.CharField(
        max_length=64,
        unique=True
    )

    def __str__(self):
        return f'{self.action} - {self.created_at}'
