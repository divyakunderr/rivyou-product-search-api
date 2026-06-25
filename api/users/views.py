from datetime import datetime, timezone

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from api.users.models import BlacklistedAccessToken
from api.users.serializers import LoginSerializer, RegisterSerializer


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(RegisterSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        user = serializer.validated_data["user"]
        return Response(
            {
                "token": str(AccessToken.for_user(user)),
                "user": {"id": user.id, "username": user.username},
            }
        )


class LogoutView(APIView):
    def post(self, request):
        raw_token = self._get_bearer_token(request)
        if not raw_token:
            return Response({"detail": "Authorization Bearer token is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = AccessToken(raw_token)
        except TokenError:
            return Response({"detail": "Invalid token."}, status=status.HTTP_401_UNAUTHORIZED)

        expires_at = datetime.fromtimestamp(token["exp"], tz=timezone.utc)
        BlacklistedAccessToken.objects.get_or_create(
            jti=token["jti"],
            defaults={"user": request.user, "expires_at": expires_at},
        )
        return Response({"message": "Logged out successfully"})

    def _get_bearer_token(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None
        return auth_header.split(" ", 1)[1].strip()
