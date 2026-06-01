import factory
from factory.django import DjangoModelFactory
from django.contrib.auth import get_user_model
from apps.urls_app.models import ShortURL

User = get_user_model()


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    username = factory.Sequence(lambda n: f"user{n}")
    password = factory.PostGenerationMethodCall("set_password", "TestPass123!")


class ShortURLFactory(DjangoModelFactory):
    class Meta:
        model = ShortURL

    user = factory.SubFactory(UserFactory)
    original_url = factory.Sequence(lambda n: f"https://example.com/page/{n}")
    short_code = factory.Sequence(lambda n: f"abc{n:04d}")
    is_active = True
