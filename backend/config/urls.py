from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.authentication.urls")),
    path("api/v1/urls/", include("apps.urls_app.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/", include("core.urls")),
    # Public redirect — must be last to avoid shadowing API routes
    path("<str:short_code>", include("apps.urls_app.redirect_urls")),
]
