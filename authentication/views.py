from django.contrib.auth import get_user_model
from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
import requests
import hostel_complaint_portal.keyconfig as kc

User = get_user_model()


class UserLogin(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        auth_code = request.data.get("auth_code")
        if not auth_code:
            return Response(
                {"error": "Authorization code not provided"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Exchange auth code for access token
        try:
            token_response = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": auth_code,
                    "client_id": kc.CLIENT_ID,
                    "client_secret": kc.CLIENT_SECRET,
                    "redirect_uri": kc.GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
            )
            token_response.raise_for_status()
            access_token = token_response.json()["access_token"]

        except requests.exceptions.RequestException as e:
            print("Google error response:", token_response.text)  # Add this line
            return Response(
                {"error": "Failed to exchange auth code for token", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get user info using the access token
        try:
            user_info_response = requests.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            user_info_response.raise_for_status()
            user_info = user_info_response.json()
        except requests.exceptions.RequestException as e:
            return Response(
                {"error": "Failed to fetch user info", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = user_info.get("email")
        if not email or not email.endswith("@pilani.bits-pilani.ac.in"):
            return Response(
                {
                    "error": "Login restricted to pilani.bits-pilani.ac.in email addresses"
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        first_name = user_info.get("given_name", "")
        last_name = user_info.get("family_name", "")

        user, created = User.objects.get_or_create(
            username=email,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'password': 'Abcd@1234'
            }
        )
        if not email.startswith("f"):
            user.is_staff = True
            user.is_superuser = True
            user.save()

        try:
            refresh = RefreshToken.for_user(user)
        except Exception as e:
            return Response(
                {"error": "Token generation failed", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
            },
            status=status.HTTP_200_OK,
        )


class IsLogged(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(
            {"message": f"User is logged in as {request.user}"},
            status=status.HTTP_200_OK,
        )
