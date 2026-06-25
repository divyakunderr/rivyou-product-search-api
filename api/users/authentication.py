from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed

from api.users.models import BlacklistedAccessToken


class BlacklistAwareJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        jti = validated_token.get("jti")
        if jti and BlacklistedAccessToken.objects.filter(jti=jti).exists():
            raise AuthenticationFailed("Token has been logged out", code="token_blacklisted")
        return super().get_user(validated_token)
