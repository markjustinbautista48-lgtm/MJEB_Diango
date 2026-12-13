from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver

from .models import LoginLog


@receiver(user_logged_in)
def record_login(sender, request, user, **kwargs):
    LoginLog.objects.create(
        user=user,
        username=user.get_username(),
        action="login",
    )


@receiver(user_logged_out)
def record_logout(sender, request, user, **kwargs):
    # `user` is None when the session was already invalid/expired.
    MJEB_username = user.get_username() if user is not None else "anonymous"
    LoginLog.objects.create(
        user=user,
        username=MJEB_username,
        action="logout",
    )