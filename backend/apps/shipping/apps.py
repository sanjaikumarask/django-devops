from django.apps import AppConfig
from django.conf import settings


class ShippingConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.shipping"

    def ready(self):
        # ---------------------------------
        # SHIPROCKET CONFIG VALIDATION
        # ---------------------------------

        enabled = getattr(settings, "SHIPROCKET_ENABLED", False)
        test_mode = getattr(settings, "SHIPROCKET_TEST_MODE", True)

        if enabled and test_mode:
            raise RuntimeError(
                "Invalid Shiprocket config: "
                "SHIPROCKET_ENABLED=True while SHIPROCKET_TEST_MODE=True"
            )

        if enabled:
            if not getattr(settings, "SHIPROCKET_EMAIL", None):
                raise RuntimeError("SHIPROCKET_EMAIL is required when shipping is enabled")

            if not getattr(settings, "SHIPROCKET_PASSWORD", None):
                raise RuntimeError("SHIPROCKET_PASSWORD is required when shipping is enabled")
