"""Django app configuration for django-iyzico."""

import logging

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)


class DjangoIyzicoConfig(AppConfig):
    """App configuration for django-iyzico."""

    name = "django_iyzico"
    verbose_name = _("Django Iyzico")
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        """App startup hook."""
        self._warn_if_sandbox_in_production()

    @staticmethod
    def _warn_if_sandbox_in_production():
        """Warn when running against the iyzico sandbox with DEBUG off (L-04).

        If a production deployment forgets to set IYZICO_BASE_URL, all traffic
        silently goes to the sandbox and real payments never settle. Emit a
        loud warning so the misconfiguration is visible.
        """
        from django.conf import settings

        try:
            from .settings import iyzico_settings

            if (
                not getattr(settings, "DEBUG", False)
                and "sandbox" in iyzico_settings.base_url
            ):
                logger.warning(
                    "IYZICO_BASE_URL points at the iyzico SANDBOX while DEBUG=False. "
                    "Real payments will NOT settle. Set IYZICO_BASE_URL to "
                    "https://api.iyzipay.com for production."
                )
        except Exception:  # pragma: no cover - never block app startup
            pass
