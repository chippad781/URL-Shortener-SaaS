from rest_framework import serializers
from .models import ShortURL


class ShortURLSerializer(serializers.ModelSerializer):
    short_url = serializers.ReadOnlyField()
    is_expired = serializers.ReadOnlyField()
    click_count = serializers.SerializerMethodField()
    custom_alias = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = ShortURL
        fields = (
            "id",
            "original_url",
            "short_code",
            "short_url",
            "is_custom_alias",
            "is_active",
            "is_expired",
            "expires_at",
            "custom_alias",
            "click_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "short_code", "is_custom_alias", "created_at", "updated_at")

    def get_click_count(self, obj):
        # Avoids N+1 — annotated in the view queryset
        return getattr(obj, "click_count", 0)

    def validate_custom_alias(self, value):
        if not value:
            return value
        if not value.replace("-", "").replace("_", "").isalnum():
            raise serializers.ValidationError(
                "Alias may only contain letters, numbers, hyphens, and underscores."
            )
        if len(value) > 50:
            raise serializers.ValidationError("Alias must be 50 characters or fewer.")
        reserved = {"api", "admin", "static", "health", "login", "register"}
        if value.lower() in reserved:
            raise serializers.ValidationError(f"'{value}' is a reserved word.")
        return value


class ShortURLCreateSerializer(serializers.Serializer):
    original_url = serializers.URLField(max_length=2048)
    custom_alias = serializers.CharField(required=False, allow_blank=True, max_length=50)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)

    def validate_custom_alias(self, value):
        if not value:
            return value
        if not value.replace("-", "").replace("_", "").isalnum():
            raise serializers.ValidationError(
                "Alias may only contain letters, numbers, hyphens, and underscores."
            )
        reserved = {"api", "admin", "static", "health", "login", "register"}
        if value.lower() in reserved:
            raise serializers.ValidationError(f"'{value}' is a reserved word.")
        return value


class ShortURLUpdateSerializer(serializers.Serializer):
    original_url = serializers.URLField(max_length=2048, required=False)
    custom_alias = serializers.CharField(required=False, allow_blank=True, max_length=50)
    is_active = serializers.BooleanField(required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
