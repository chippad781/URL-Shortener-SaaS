from django.urls import path
from .views import ShortURLViewSet

url_list = ShortURLViewSet.as_view({"get": "list", "post": "create"})
url_detail = ShortURLViewSet.as_view({"get": "retrieve", "put": "update", "delete": "destroy"})

urlpatterns = [
    path("", url_list, name="url-list"),
    path("<uuid:pk>/", url_detail, name="url-detail"),
]
