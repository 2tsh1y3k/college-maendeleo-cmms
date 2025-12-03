# core/apps.py
from django.apps import AppConfig

class CoreConfig(AppConfig):
    name = 'core'
    verbose_name = "Core (CMMS core utilities)"

    def ready(self):
        # Import signals to register them
        from . import signals  # noqa: F401
