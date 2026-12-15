import unittest

from paa.database.db import Database
from paa.database.user_repository import UserRepository
from paa.errors import AuthenticationError, ValidationError
from paa.services.account_service import AccountService
from paa.services.security import PasswordHasher


class AccountTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.users = UserRepository(self.db)
        self.svc = AccountService(self.users, PasswordHasher(iterations=1000))

    def test_at01_register_valid(self):
        u = self.svc.register("Sara Ali", "sara@test.com", "Passw0rd1")
        self.assertIsNotNone(u.id)
        stored = self.users.find_by_email("sara@test.com")
        self.assertNotIn("Passw0rd1", stored.password_hash)       # C1: hashed
        self.assertEqual(self.svc.login("sara@test.com", "Passw0rd1").id, u.id)

    def test_at02_duplicate_email(self):
        self.svc.register("Sara Ali", "sara@test.com", "Passw0rd1")
        with self.assertRaises(ValidationError) as cm:
            self.svc.register("Sara Ali", "SARA@test.com", "Passw0rd1")
        self.assertEqual(cm.exception.field, "email")
        self.assertEqual(self.db.query_one("SELECT COUNT(*) c FROM users")["c"], 1)

    def test_at02_short_password(self):
        with self.assertRaises(ValidationError) as cm:
            self.svc.register("Omar Said", "omar@test.com", "Pass12")
        self.assertEqual(cm.exception.field, "password")
        self.assertEqual(self.db.query_one("SELECT COUNT(*) c FROM users")["c"], 0)

    def test_at03_login_wrong_password(self):
        self.svc.register("Sara Ali", "sara@test.com", "Passw0rd1")
        with self.assertRaises(AuthenticationError):
            self.svc.login("sara@test.com", "wrongpass")

    def test_at04_profile_and_password(self):
        sara = self.svc.register("Sara Ali", "sara@test.com", "Passw0rd1")
        self.svc.register("Omar Said", "omar@test.com", "Passw0rd1")
        self.svc.update_profile(sara.id, "Sara A. Ali", "sara.new@test.com", "+201234567890")
        self.assertEqual(self.users.get(sara.id).email, "sara.new@test.com")
        with self.assertRaises(ValidationError):                  # duplicate email
            self.svc.update_profile(sara.id, "Sara", "omar@test.com", "")
        self.assertEqual(self.users.get(sara.id).email, "sara.new@test.com")
        with self.assertRaises(ValidationError):                  # wrong current password
            self.svc.change_password(sara.id, "wrongpass", "NewPass99")
        self.svc.change_password(sara.id, "Passw0rd1", "NewPass99")
        self.assertEqual(self.svc.login("sara.new@test.com", "NewPass99").id, sara.id)
        with self.assertRaises(AuthenticationError):
            self.svc.login("sara.new@test.com", "Passw0rd1")


if __name__ == "__main__":
    unittest.main()
