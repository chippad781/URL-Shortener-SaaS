from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class URLCreateThrottle(UserRateThrottle):
    """Limit URL creation: 20 per hour per authenticated user."""
    scope = "url_create"
    rate = "20/hour"


class RedirectThrottle(AnonRateThrottle):
    """Limit redirect hits: 200 per minute per IP."""
    scope = "redirect"
    rate = "200/min"


class LoginThrottle(AnonRateThrottle):
    """Limit login attempts: 10 per minute per IP."""
    scope = "login"
    rate = "10/min"
