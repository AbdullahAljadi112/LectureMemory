
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class AccountsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            first_name="Test",
            last_name="User",
            email="test@example.com",
            password="TestPass@12345"
        )

    def test_register(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newuser",
                "first_name": "New",
                "last_name": "User",
                "email": "new@example.com",
                "password": "StrongPass@12345",
                "confirm_password": "StrongPass@12345",
            }
        )

        self.assertTrue(
            User.objects.filter(username="newuser").exists()
        )
        self.assertRedirects(response, reverse("accounts:profile"))

    def test_login(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "testuser",
                "password": "TestPass@12345",
            }
        )

        self.assertIn("_auth_user_id", self.client.session)

    def test_invalid_login(self):
        self.client.post(
            reverse("accounts:login"),
            {
                "username": "testuser",
                "password": "wrongpassword",
            }
        )

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("accounts:profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "testuser")

    def test_edit_profile(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:edit_profile"),
            {
                "username": "updateduser",
                "first_name": "Updated",
                "last_name": "User",
                "email": "updated@example.com",
            }
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.username, "updateduser")
        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.email, "updated@example.com")
        self.assertRedirects(response, reverse("accounts:profile"))

    def test_duplicate_username(self):
        User.objects.create_user(
            username="anotheruser",
            email="another@example.com",
            password="AnotherPass@12345"
        )

        self.client.force_login(self.user)

        self.client.post(
            reverse("accounts:edit_profile"),
            {
                "username": "anotheruser",
                "first_name": "Test",
                "last_name": "User",
                "email": "test@example.com",
            }
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "testuser")

    def test_duplicate_email(self):
        User.objects.create_user(
            username="anotheruser",
            email="another@example.com",
            password="AnotherPass@12345"
        )

        self.client.force_login(self.user)

        self.client.post(
            reverse("accounts:edit_profile"),
            {
                "username": "testuser",
                "first_name": "Test",
                "last_name": "User",
                "email": "another@example.com",
            }
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "test@example.com")

    def test_change_password(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:change_password"),
            {
                "old_password": "TestPass@12345",
                "new_password1": "UpdatedPass@67890",
                "new_password2": "UpdatedPass@67890",
            }
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password("UpdatedPass@67890")
        )
        self.assertIn("_auth_user_id", self.client.session)
        self.assertRedirects(response, reverse("accounts:profile"))

    def test_wrong_old_password(self):
        self.client.force_login(self.user)

        self.client.post(
            reverse("accounts:change_password"),
            {
                "old_password": "wrongpassword",
                "new_password1": "UpdatedPass@67890",
                "new_password2": "UpdatedPass@67890",
            }
        )

        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password("TestPass@12345")
        )

    def test_password_mismatch(self):
        self.client.force_login(self.user)

        self.client.post(
            reverse("accounts:change_password"),
            {
                "old_password": "TestPass@12345",
                "new_password1": "UpdatedPass@67890",
                "new_password2": "DifferentPass@67890",
            }
        )

        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password("TestPass@12345")
        )

    def test_logout(self):
        self.client.force_login(self.user)

        self.client.post(reverse("accounts:logout"))

        self.assertNotIn("_auth_user_id", self.client.session)

    def test_protected_pages(self):
        pages = [
            "accounts:profile",
            "accounts:edit_profile",
            "accounts:change_password",
        ]

        for page in pages:
            with self.subTest(page=page):
                response = self.client.get(reverse(page))
                self.assertEqual(response.status_code, 302)
                self.assertIn(
                    reverse("accounts:login"),
                    response.url
                )
