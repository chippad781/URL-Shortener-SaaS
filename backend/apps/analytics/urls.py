from django.urls import path
from .views import TopURLsView, URLAnalyticsView

urlpatterns = [
    path("top-urls/", TopURLsView.as_view(), name="analytics-top-urls"),
    path("<uuid:url_id>/", URLAnalyticsView.as_view(), name="analytics-detail"),
]
