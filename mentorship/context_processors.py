from django.conf import settings


def debug_flag(request):
    """Expose DEBUG and Google-auth availability to templates."""
    return {
        "debug": settings.DEBUG,
        "google_oauth_enabled": settings.GOOGLE_OAUTH_ENABLED,
    }
