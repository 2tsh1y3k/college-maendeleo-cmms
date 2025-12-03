# core/utils.py
import threading
import hashlib

_thread_locals = threading.local()

def set_current_request(request):
    _thread_locals.request = request

def get_current_request():
    return getattr(_thread_locals, 'request', None)

def set_current_user(user):
    _thread_locals.user = user

def get_current_user():
    # prefer request.user if available
    req = get_current_request()
    if req is not None and hasattr(req, "user"):
        return req.user
    return getattr(_thread_locals, 'user', None)

def compute_sha256_filefield(file_field):
    """
    Compute sha256 for Django FileField (file-like).
    """
    hasher = hashlib.sha256()
    file_field.seek(0)
    for chunk in file_field.chunks():
        hasher.update(chunk)
    file_field.seek(0)
    return hasher.hexdigest()
