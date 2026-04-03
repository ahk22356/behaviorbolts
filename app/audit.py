"""
Audit trail helper — logs every clinical record change for OIG compliance.
"""

from flask import request

from app import db
from app.models import AuditLog


def log_audit(action, table_name, record_id, description=None,
              field_changed=None, old_value=None, new_value=None,
              user_id=None, user_name=None):
    """Write an immutable audit log entry."""
    entry = AuditLog(
        action=action,
        table_name=table_name,
        record_id=record_id,
        description=description,
        field_changed=field_changed,
        old_value=str(old_value) if old_value is not None else None,
        new_value=str(new_value) if new_value is not None else None,
        user_id=user_id,
        user_name=user_name or "system",
        ip_address=request.remote_addr if request else None,
    )
    db.session.add(entry)


def log_create(table_name, record_id, description=None, user_name=None):
    log_audit("CREATE", table_name, record_id, description=description, user_name=user_name)


def log_update(table_name, record_id, field, old_val, new_val, user_name=None):
    if str(old_val) != str(new_val):
        log_audit(
            "UPDATE", table_name, record_id,
            field_changed=field, old_value=old_val, new_value=new_val,
            description=f"Changed {field}", user_name=user_name,
        )


def log_delete(table_name, record_id, description=None, user_name=None):
    log_audit("DELETE", table_name, record_id, description=description, user_name=user_name)


def log_export(table_name, record_id, description=None, user_name=None):
    log_audit("EXPORT", table_name, record_id, description=description, user_name=user_name)
