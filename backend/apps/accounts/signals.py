from django.dispatch import receiver
from allauth.socialaccount.signals import social_account_added
from django.db import transaction

from .models import SocialProfile


@receiver(social_account_added)
def create_social_profile(sender, request, sociallogin, **kwargs):
    """
    Create or update SocialProfile when a social account is added.

    Guarantees:
    - One SocialProfile per user (OneToOne)
    - (provider, uid) uniqueness is preserved
    - extra_data is never NULL
    - Idempotent across multiple logins
    """

    account = sociallogin.account
    user = account.user

    # Defensive: allauth SHOULD give dict, but don't trust external libs
    extra_data = account.extra_data or {}

    # Atomic to avoid race conditions on concurrent logins
    with transaction.atomic():
        SocialProfile.objects.update_or_create(
            user=user,
            defaults={
                "provider": account.provider,
                "uid": account.uid,
                "extra_data": extra_data,
            },
        )
