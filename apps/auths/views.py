from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.common.mixins import ViewHelperMixin

from .serializers import (
    UserLoginSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
    UserUpdateSerializer,
)

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"

class UserViewSet(ViewHelperMixin, ViewSet):
    @action(
        detail=False,
        methods=["post"],
        url_path="register",
        permission_classes=[AllowAny],
    )
    def register(self, request: Request) -> Response:
        serializer = UserRegistrationSerializer(data=request.data)
        self.get_validated_data(serializer)
        user = serializer.save()
        return Response(
            UserProfileSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="login",
        permission_classes=[AllowAny],
    )
    def login(self, request: Request) -> Response:
        serializer = UserLoginSerializer(data=request.data)
        validated_data = self.get_validated_data(serializer)
        user=validated_data["user"]
        refresh = RefreshToken.for_user(user)
        headers = {
            ACCESS_TOKEN_HEADER: str(refresh.access_token),
            REFRESH_TOKEN_HEADER: str(refresh),
        }
        return Response(
            UserProfileSerializer(user).data,
            status=status.HTTP_200_OK,
            headers=headers,
        )
    @action(
        detail=False,
        methods=["get", "path"],
        url_path="me",
        permission_classes=[IsAuthenticated],
    )
    def me(self, request: Request) -> Response:
        if request.method == "GET":
            return Response(
                UserProfileSerializer(request.user).data,
                status=status.HTTP_200_OK,
            )
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        self.get_validated_data(serializer)
        serializer.save()
        return Response(
            UserProfileSerializer(request.user).data,
            status=status.HTTP_200_OK,
        )
class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = (AllowAny)
    def post(
        self,
        request: Request,
        *args: object,
        **kwargs: object,
    ) -> Response:
        response = super().post(request, *args, **kwargs)
        if (
            response.status_code == status.HTTP_200_OK
            and isinstance(response.data, dict)
        ):
            access_token = response.data.pop("access", None)
            response.data.pop("refresh", None)
            if access_token:
                response[ACCESS_TOKEN_HEADER] = access_token
        return response