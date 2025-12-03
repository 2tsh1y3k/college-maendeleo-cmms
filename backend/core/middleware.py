# core/middleware.py
from django.utils.deprecation import MiddlewareMixin
from .utils import set_current_request, set_current_user

class ThreadLocalMiddleware(MiddlewareMixin):
    """
    Save the current request and user in thread-local storage so that signals can
    access request.user and IP address even outside views.
    Add this middleware early in MIDDLEWARE settings.
    """
    def process_request(self, request):
        set_current_request(request)
        # set explicitly too (fallback)
        set_current_user(getattr(request, 'user', None))

    def process_response(self, request, response):
        # cleanup optional (thread locals ephemeral per thread)
        return response
