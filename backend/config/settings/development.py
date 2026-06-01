from .base import *  # noqa

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Disable throttling in dev for easier testing
REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []
