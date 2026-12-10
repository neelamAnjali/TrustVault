
from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_document, name='upload_document'),

    path('my-documents/', views.my_documents, name='my_documents'),

    path('view/<int:document_id>/', views.view_document, name='view_document'),

    path('preview/<int:document_id>/', views.preview_document, name='preview_document'),

    path('share/<int:document_id>/', views.share_document, name='share_document'),

    path('manage-shares/<int:document_id>/', views.manage_shares, name='manage_shares'),

    path('revoke/<int:document_id>/<int:share_id>/', views.revoke_share, name='revoke_share'),

    path('audit/', views.audit_dashboard, name='audit_dashboard'),
    path(
    'shared-with-me/',
    views.shared_with_me,
    name='shared_with_me'
),
path(
    'delete/<int:document_id>/',
    views.delete_document,
    name='delete_document'
),
]
