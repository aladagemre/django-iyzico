"""Django settings configuration for django-iyzico."""

from typing import Any, Dict, List, Optional

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def get_setting(name: str, default: Any = None, required: bool = False) -> Any:
    """
    Get a django-iyzico setting from Django settings.

    Args:
        name: Setting name (without IYZICO_ prefix)
        default: Default value if setting not found
        required: Whether the setting is required

    Returns:
        Setting value

    Raises:
        ImproperlyConfigured: If required setting is not found
    """
    setting_name = f"IYZICO_{name}"
    value = getattr(settings, setting_name, default)

    if required and value is None:
        raise ImproperlyConfigured(
            f"{setting_name} is required. Please add it to your Django settings."
        )

    return value


class IyzicoSettings:
    """Central configuration for Iyzico settings."""

    @property
    def api_key(self) -> str:
        """Iyzico API key."""
        return get_setting("API_KEY", required=True)

    @property
    def secret_key(self) -> str:
        """Iyzico secret key."""
        return get_setting("SECRET_KEY", required=True)

    @property
    def base_url(self) -> str:
        """
        Iyzico base URL.

        Defaults to sandbox URL. Use production URL in production:
        - Sandbox: https://sandbox-api.iyzipay.com
        - Production: https://api.iyzipay.com
        """
        return get_setting("BASE_URL", default="https://sandbox-api.iyzipay.com")

    @property
    def locale(self) -> str:
        """Default locale for Iyzico requests."""
        return get_setting("LOCALE", default="tr")

    @property
    def currency(self) -> str:
        """Default currency for Iyzico payments."""
        return get_setting("CURRENCY", default="TRY")

    @property
    def store_card_data(self) -> bool:
        """
        Whether to store card data (last 4 digits, card family, etc.).

        Note: Full card numbers are NEVER stored for PCI DSS compliance.
        """
        return get_setting("STORE_CARD_DATA", default=True)

    @property
    def enable_3d_secure(self) -> bool:
        """Whether 3D Secure is enabled by default."""
        return get_setting("ENABLE_3D_SECURE", default=True)

    @property
    def callback_url(self) -> str:
        """Callback URL for 3D Secure payments."""
        return get_setting("CALLBACK_URL", default="/iyzico/callback/")

    @property
    def webhook_url(self) -> str:
        """Webhook URL for payment notifications."""
        return get_setting("WEBHOOK_URL", default="/iyzico/webhook/")

    @property
    def webhook_secret(self) -> Optional[str]:
        """
        Merchant secret key used to verify iyzico webhook signatures.

        iyzico signs webhook notifications (header ``X-IYZ-SIGNATURE-V3``) with
        the merchant ``secretKey`` -- the SAME value as ``IYZICO_SECRET_KEY``,
        not a separate "webhook secret". For convenience this defaults to
        ``IYZICO_SECRET_KEY`` when ``IYZICO_WEBHOOK_SECRET`` is not explicitly
        set, so signature validation works out of the box once the webhook
        feature is enabled on your iyzico account.

        The sentinel is ``None`` (not ``""``): an unset secret is treated as a
        configuration error (validation fails closed), never as "disabled".
        """
        explicit = get_setting("WEBHOOK_SECRET", default=None)
        if explicit:
            return explicit
        # Fall back to the merchant secret key, which is what iyzico actually
        # signs webhooks with.
        return get_setting("SECRET_KEY", default=None)

    @property
    def webhook_allowed_ips(self) -> List[str]:
        """
        List of allowed IP addresses for webhook requests.

        If set, only requests from these IPs will be accepted.
        Leave empty to allow all IPs.

        Example:
            IYZICO_WEBHOOK_ALLOWED_IPS = [
                "185.201.20.0/24",  # Iyzico webhook IPs
                "127.0.0.1",        # Localhost for testing
            ]
        """
        return get_setting("WEBHOOK_ALLOWED_IPS", default=[])

    @property
    def trust_x_forwarded_for(self) -> bool:
        """
        Whether to trust X-Forwarded-For header for client IP detection.

        WARNING: Only set this to True if your application is behind a trusted
        reverse proxy (nginx, HAProxy, load balancer) that properly sets this
        header. If set to True without a trusted proxy, attackers can spoof
        their IP address and bypass IP-based security controls.

        Default: False (secure by default)

        Security Note:
            If you're behind a reverse proxy, set IYZICO_TRUST_X_FORWARDED_FOR=True
            to correctly detect client IP addresses through the proxy.
        """
        return get_setting("TRUST_X_FORWARDED_FOR", default=False)

    @property
    def strict_ip_validation(self) -> bool:
        """
        Whether to require IP addresses for all payment operations.

        When True (recommended for production), IP address is required for all
        buyer info and refund operations. Raises validation error if missing.

        When False (development only), allows fallback to default IP address.

        Default: True (strict mode - production safe)

        Security Note:
            Iyzico API requires valid IP addresses. Setting this to False and
            using default IP (127.0.0.1) will cause API rejections in production.
        """
        return get_setting("STRICT_IP_VALIDATION", default=True)

    @property
    def default_ip(self) -> str:
        """
        Default IP address to use when strict validation is disabled.

        WARNING: This is for development/testing only. Iyzico will reject
        localhost IPs in production. Always capture real user IP addresses.

        Default: "127.0.0.1"

        Note: This setting is ignored when IYZICO_STRICT_IP_VALIDATION is True.
        """
        return get_setting("DEFAULT_IP", default="127.0.0.1")

    def get_options(self) -> Dict[str, str]:
        """
        Get Iyzico API options dict.

        Returns:
            Dict with api_key, secret_key, and base_url
        """
        return {
            "api_key": self.api_key,
            "secret_key": self.secret_key,
            "base_url": self.base_url,
        }


# Global settings instance
iyzico_settings = IyzicoSettings()
