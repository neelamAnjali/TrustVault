
import os

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponseForbidden
from django.views.decorators.http import require_GET, require_POST
from django.contrib import messages
from django.utils import timezone

from .models import Document, DocumentShare, AuditLog
from .forms import DocumentUploadForm
from .sharing_forms import DocumentShareForm
from .audit import log_event, verify_audit_chain


# 1. Upload Document
@login_required
def upload_document(request):
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)

        if form.is_valid():
            document = form.save(commit=False)
            document.owner = request.user
            document.save()

            log_event(
                request.user,
                'DOCUMENT_UPLOADED',
                document,
                {'title': document.title}
            )

            return redirect('my_documents')
    else:
        form = DocumentUploadForm()

    return render(
        request,
        'documents/upload.html',
        {'form': form}
    )


# 2. Display My Documents
@login_required
def my_documents(request):
    documents = Document.objects.filter(
        owner=request.user
    ).order_by('-uploaded_at')

    return render(
        request,
        'documents/my_documents.html',
        {'documents': documents}
    )


# 3. Secure Document Download
@login_required
@require_GET
def view_document(request, document_id):
    document = get_object_or_404(
        Document,
        id=document_id
    )

    is_owner = document.owner_id == request.user.id

    has_download_permission = DocumentShare.objects.filter(
        document=document,
        shared_with=request.user,
        permission=DocumentShare.Permission.DOWNLOAD,
        is_active=True
    ).exists()

    if not (is_owner or has_download_permission):
        log_event(
            request.user,
            'DOWNLOAD_DENIED',
            document
        )

        return HttpResponseForbidden(
            'You do not have permission to download this document.'
        )

    log_event(
        request.user,
        'DOCUMENT_DOWNLOADED',
        document
    )

    response = FileResponse(
        document.file.open('rb'),
        as_attachment=True,
        filename=os.path.basename(document.file.name)
    )

    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'private, no-store'

    return response


# 4. Secure Document Preview
@login_required
@require_GET
def preview_document(request, document_id):
    document = get_object_or_404(
        Document,
        id=document_id
    )

    is_owner = document.owner_id == request.user.id

    active_share = DocumentShare.objects.filter(
        document=document,
        shared_with=request.user,
        is_active=True
    ).first()

    if not is_owner and active_share is None:
        log_event(
            request.user,
            'PREVIEW_DENIED',
            document
        )

        return HttpResponseForbidden(
            'You do not have permission to view this document.'
        )

    extension = os.path.splitext(document.file.name)[1].lower()

    allowed_preview_types = {
        '.pdf': 'application/pdf',
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.txt': 'text/plain',
    }

    content_type = allowed_preview_types.get(extension)

    if content_type is None:
        return HttpResponseForbidden(
            'Preview is not supported for this file type.'
        )

    log_event(
        request.user,
        'DOCUMENT_PREVIEWED',
        document
    )

    response = FileResponse(
        document.file.open('rb'),
        as_attachment=False,
        content_type=content_type
    )

    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'private, no-store'
    response['Content-Security-Policy'] = "default-src 'none'; sandbox"

    return response


# 5. Share Document
@login_required
def share_document(request, document_id):
    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    if request.method == 'POST':
        form = DocumentShareForm(
            request.POST,
            document=document
        )

        if form.is_valid():
            recipient = form.recipient

            DocumentShare.objects.update_or_create(
                document=document,
                shared_with=recipient,
                defaults={
                    'permission': form.cleaned_data['permission'],
                    'is_active': True,
                    'revoked_at': None,
                }
            )

            log_event(
                request.user,
                'DOCUMENT_SHARED',
                document,
                {
                    'recipient': recipient.username,
                    'permission': form.cleaned_data['permission']
                }
            )

            messages.success(
                request,
                f'Document shared successfully with {recipient.username}.'
            )

            return redirect(
                'manage_shares',
                document_id=document.id
            )

    else:
        form = DocumentShareForm(document=document)

    return render(
        request,
        'documents/share.html',
        {
            'form': form,
            'document': document
        }
    )


# 6. Manage Shared Documents
@login_required
def manage_shares(request, document_id):
    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    shares = DocumentShare.objects.filter(
        document=document
    ).select_related(
        'shared_with'
    ).order_by('-shared_at')

    return render(
        request,
        'documents/manage_shares.html',
        {
            'document': document,
            'shares': shares
        }
    )


# 7. Revoke Document Access
@login_required
@require_POST
def revoke_share(request, document_id, share_id):
    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    share = get_object_or_404(
        DocumentShare,
        id=share_id,
        document=document
    )

    if share.is_active:
        share.is_active = False
        share.revoked_at = timezone.now()

        share.save(
            update_fields=['is_active', 'revoked_at']
        )

        log_event(
            request.user,
            'ACCESS_REVOKED',
            document,
            {'recipient': share.shared_with.username}
        )

        messages.success(
            request,
            f'Access revoked for {share.shared_with.username}.'
        )

    return redirect(
        'manage_shares',
        document_id=document.id
    )


# 8. Audit Dashboard

@login_required
def audit_dashboard(request):

    logs = AuditLog.objects.filter(
        document__owner=request.user
    ).select_related(
        'actor',
        'document'
    ).order_by('-id')[:200]

    integrity = verify_audit_chain()

    return render(
        request,
        'documents/audit_dashboard.html',
        {
            'logs': logs,
            'integrity': integrity
        }
    )


# Documents Shared With Me
@login_required
def shared_with_me(request):

    shares = DocumentShare.objects.filter(
        shared_with=request.user,
        is_active=True
    ).select_related(
        'document',
        'document__owner'
    ).order_by('-shared_at')

    return render(
        request,
        'documents/shared_with_me.html',
        {'shares': shares}
    )

# Delete Document
@login_required
@require_POST
def delete_document(request, document_id):

    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    title = document.title

    log_event(
        request.user,
        'DOCUMENT_DELETED',
        document,
        {'title': title}
    )

    document.file.delete(save=False)
    document.delete()

    messages.success(
        request,
        f'{title} deleted successfully.'
    )

    return redirect('my_documents')
