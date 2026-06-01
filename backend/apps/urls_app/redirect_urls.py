from django.urls import path
from .redirect_view import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(), name="url-redirect"),
]
