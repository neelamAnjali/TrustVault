
import hashlib
import json

from django.db import transaction
from .models import AuditLog


def calculate_event_hash(
    actor_id,
    document_id,
    action,
    details,
    previous_hash
):
    event_data = {
        'actor_id': actor_id,
        'document_id': document_id,
        'action': action,
        'details': details or {},
        'previous_hash': previous_hash,
    }

    serialized = json.dumps(
        event_data,
        sort_keys=True,
        separators=(',', ':')
    )

    return hashlib.sha256(
        serialized.encode('utf-8')
    ).hexdigest()


@transaction.atomic
def log_event(actor, action, document=None, details=None):

    last_log = AuditLog.objects.select_for_update().order_by(
        '-id'
    ).first()

    previous_hash = (
        last_log.event_hash if last_log
        else '0' * 64
    )

    event_hash = calculate_event_hash(
        actor.pk if actor else None,
        document.pk if document else None,
        action,
        details or {},
        previous_hash
    )

    return AuditLog.objects.create(
        actor=actor,
        document=document,
        action=action,
        details=details or {},
        previous_hash=previous_hash,
        event_hash=event_hash
    )


# Verify the complete audit hash chain
def verify_audit_chain():

    logs = AuditLog.objects.all().order_by('id')

    expected_previous_hash = '0' * 64

    for log in logs:

        if log.previous_hash != expected_previous_hash:
            return {
                'valid': False,
                'message': 'Audit chain broken: previous hash mismatch.',
                'record_id': log.id
            }

        expected_hash = calculate_event_hash(
            log.actor_id,
            log.document_id,
            log.action,
            log.details,
            log.previous_hash
        )

        if log.event_hash != expected_hash:
            return {
                'valid': False,
                'message': 'Audit record has been modified.',
                'record_id': log.id
            }

        expected_previous_hash = log.event_hash

    return {
        'valid': True,
        'message': 'All audit records passed integrity verification.',
        'record_id': None
    }
