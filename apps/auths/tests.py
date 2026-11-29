from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class AuthAPITestCase(APITestCase):
    def test_register_user(self) -> None:
        url = reverse("register")
        data = {
            "email": "newuser@example.com",
            "first_name": "New",
            "last_name": "User",
            "password": "StrongPassword123",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["email"], data["email"])

    def test_login_user(self) -> None:
        register_url = reverse("register")
        user_data = {
            "email": "loginuser@example.com",
            "first_name": "Login",
            "last_name": "User",
            "password": "StrongPassword123",
        }

        self.client.post(
            register_url,
            user_data,
            format="json",
        )

        login_url = reverse("token_obtain_pair")
        response = self.client.post(
            login_url,
            {
                "email": user_data["email"],
                "password": user_data["password"],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_profile_requires_authentication(self) -> None:
        url = reverse("profile")

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
