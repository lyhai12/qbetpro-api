from rest_framework import status
from rest_framework.test import APITestCase


class UsersTest(APITestCase):
    def setUp(self):
        """
        Prepare initial setup for test
        """
        self.username = "TESTUSERNAME"
        self.first_name = "TESTFIRSTNAME"
        self.last_name = "TESTLASTNAME"
        self.email = "TESTEMAIL@DOMAIN.COM"
        self.phone = "+251-111-1111"
        self.role = "admin"
        self.sex = "MALE"
        self.type = "pregnant"
        self.bod = "2000-09-30"

    def test_create_mulug_user(self):
        """
        Test create MuluG Officer
        """
        data = {
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "sex": self.sex,
        }
        # url = reverse('users')

        response = self.client.post("/users/", data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_mulug_patient(self):
        """
        Test create Supplier
        """
        test_user_data = {
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "role": self.role,
            "sex": self.sex,
        }

        patient_data = {"user": test_user_data, "type": self.type, "bod": self.bod}

        response = self.client.post("/users/patient/new/", patient_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        print(response.data)

    def test_(self):
        """
        Test create Client
        """
        pass

    def test_edit_user_data(self):
        """
        Test updating user data
        """
        pass

    def test_delete_user(self):
        """
        Test deleting user
        """
        pass
