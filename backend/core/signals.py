# core/signals.py
import sys
import logging
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from django.forms.models import model_to_dict
from .models import AuditTrail, StudentDocument
from .utils import get_current_user, get_current_request, compute_sha256_filefield

# Models to ignore from auditing
EXCLUDE_MODELS = {
    'core.audittrail',
    'admin.logentry',
    'sessions.session',
    'contenttypes.contenttype',
}


# =========================================================
# PRE SAVE
# =========================================================
@receiver(pre_save)
def core_pre_save(sender, instance, **kwargs):
    model_label = f"{sender._meta.app_label}.{sender._meta.model_name}"

    if model_label in EXCLUDE_MODELS:
        return

    # Skip audit during migrations
    if 'migrate' in sys.argv or 'makemigrations' in sys.argv:
        return

    # store snapshot
    if instance.pk:
        try:
            old = sender.objects.filter(pk=instance.pk).values().first()
            instance._pre_save_snapshot = old
        except Exception:
            instance._pre_save_snapshot = None
    else:
        instance._pre_save_snapshot = None

    # Compute sha256 for StudentDocument
    if isinstance(instance, StudentDocument):
        if instance.file and (not instance.sha256):
            try:
                instance.file.open()
                instance.sha256 = compute_sha256_filefield(instance.file)
            except Exception:
                pass


# =========================================================
# DIFF GENERATOR
# =========================================================
def make_diff(old: dict, new: dict):
    diff = {}
    old = old or {}
    for k, v_new in new.items():
        v_old = old.get(k)
        # JSON-safe comparison
        if v_old != v_new:
            diff[k] = {
                'old': str(v_old),
                'new': str(v_new)
            }
    return diff or None


# =========================================================
# POST SAVE
# =========================================================
@receiver(post_save)
def core_post_save(sender, instance, created, **kwargs):
    model_label = f"{sender._meta.app_label}.{sender._meta.model_name}"
