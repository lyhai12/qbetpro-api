from django.db import transaction
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken


def blacklist_token(token_string):
    try:
        token = RefreshToken(token_string)
        token.blacklist()
    except Exception:
        pass


@transaction.atomic
def blacklist_user_tokens(user):
    tokens = OutstandingToken.objects.filter(user=user).order_by("-id")[:1]

    # Blacklist each token
    for token in tokens:
        blacklist_token(token.token)
