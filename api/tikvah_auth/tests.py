from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

TEST_ACCOUNT_USERNAME = "testAdmin"
TEST_ACCOUNT_PASSWORD = "testAdminPassword"
TEST_ACCOUNT_FIRSTNAME = "Test"
TEST_ACCOUNT_LASTNAME = "Admin"
TEST_ACCOUNT_EMAIL = "testadminemail@awuraplc.org"
TEST_ACCOUNT_PHONE = "98765432"
TEST_ACCOUNT_ROLE = "admin"


class AuthTest(APITestCase):
    def setUp(self):
        """
        Prepare initial setup for test
        """
        self.test_admin_account = get_user_model().objects.create(
            username=TEST_ACCOUNT_USERNAME,
            email=TEST_ACCOUNT_EMAIL,
            password=make_password(TEST_ACCOUNT_PASSWORD),
            first_name=TEST_ACCOUNT_FIRSTNAME,
            last_name=TEST_ACCOUNT_LASTNAME,
            phone=TEST_ACCOUNT_PHONE,
            role=TEST_ACCOUNT_ROLE,
        )
        self.test_admin_account.save()

    def test_auth_incorrect_credentials(self):
        """
        Incorrect username and passowrd
        """
        login_url = reverse("login")
        data = {
            "username": TEST_ACCOUNT_USERNAME,
            "password": TEST_ACCOUNT_PASSWORD + "Make Bad Password",
        }
        response = self.client.post(login_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_auth_correct_credentials(self):
        """
        Correct username and password
        """
        login_url = reverse("login")
        data = {"username": TEST_ACCOUNT_USERNAME, "password": TEST_ACCOUNT_PASSWORD}
        user_token, _ = Token.objects.get_or_create(user=self.test_admin_account)

        response = self.client.post(login_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue("token" in response.data)
        self.assertEqual(response.data["token"], user_token.key)

    def test_auth_response_data(self):
        """
        Test if correct data is returned on successful login
        """
        login_url = reverse("login")
        data = {"username": TEST_ACCOUNT_USERNAME, "password": TEST_ACCOUNT_PASSWORD}
        response = self.client.post(login_url, data, format="json")

        # test user data
        self.assertEqual(response.data["first_name"], TEST_ACCOUNT_FIRSTNAME)
        self.assertEqual(response.data["last_name"], TEST_ACCOUNT_LASTNAME)
        self.assertEqual(response.data["phone"], TEST_ACCOUNT_PHONE)
        self.assertEqual(response.data["email"], TEST_ACCOUNT_EMAIL)
        self.assertEqual(
            response.data["position"], ""
        )  # intentionally left blank - to test uninserted data
        self.assertEqual(response.data["role"], TEST_ACCOUNT_ROLE)
