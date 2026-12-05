import json
import os
import tempfile
import unittest

from auth import (AuthError, DEMO_EMAIL, DEMO_PASSWORD, UserStore,
                  hash_password, verify_password)


class PasswordHashingTests(unittest.TestCase):
    def test_correct_password_verifies(self):
        record = hash_password("secret123")
        self.assertTrue(verify_password("secret123", record))

    def test_wrong_password_fails(self):
        record = hash_password("secret123")
        self.assertFalse(verify_password("secret124", record))

    def test_same_password_gets_different_salt_and_hash(self):
        first, second = hash_password("secret123"), hash_password("secret123")
        self.assertNotEqual(first["salt"], second["salt"])
        self.assertNotEqual(first["hash"], second["hash"])

    def test_plain_password_not_in_record(self):
        record = hash_password("secret123")
        self.assertNotIn("secret123", json.dumps(record))


class UserStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "users.json")
        self.store = UserStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_register_then_authenticate(self):
        self.store.register("new@user.com", "password1")
        self.assertTrue(self.store.authenticate("new@user.com", "password1"))

    def test_wrong_password_rejected(self):
        self.store.register("new@user.com", "password1")
        self.assertFalse(self.store.authenticate("new@user.com", "password2"))

    def test_unknown_user_rejected(self):
        self.assertFalse(self.store.authenticate("nobody@user.com", "password1"))

    def test_email_is_case_and_space_insensitive(self):
        self.store.register("  Mixed@Case.com ", "password1")
        self.assertTrue(self.store.authenticate("mixed@case.com", "password1"))

    def test_duplicate_email_rejected(self):
        self.store.register("dup@user.com", "password1")
        with self.assertRaises(AuthError) as ctx:
            self.store.register("DUP@user.com", "password2")
        self.assertIn("already exists", str(ctx.exception))

    def test_invalid_email_rejected(self):
        with self.assertRaises(AuthError):
            self.store.register("not-an-email", "password1")

    def test_weak_password_rejected(self):
        with self.assertRaises(AuthError):
            self.store.register("weak@user.com", "short1")
        self.assertFalse(self.store.authenticate("weak@user.com", "short1"))

    def test_accounts_persist_between_runs(self):
        self.store.register("keep@user.com", "password1")
        reopened = UserStore(self.path)
        self.assertTrue(reopened.authenticate("keep@user.com", "password1"))

    def test_password_is_not_saved_in_plain_text(self):
        self.store.register("safe@user.com", "password1")
        with open(self.path, encoding="utf-8") as f:
            self.assertNotIn("password1", f.read())

    def test_corrupt_file_raises_auth_error(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{ this is not json")
        with self.assertRaises(AuthError):
            UserStore(self.path)

    def test_demo_account_seeded_on_first_run_only(self):
        path = os.path.join(self.tmp.name, "seeded.json")
        seeded = UserStore(path, seed_demo=True)
        self.assertTrue(seeded.authenticate(DEMO_EMAIL, DEMO_PASSWORD))
        # A second start must not re-create the demo account if it was removed.
        with open(path, "w", encoding="utf-8") as f:
            json.dump({}, f)
        again = UserStore(path, seed_demo=True)
        self.assertFalse(again.authenticate(DEMO_EMAIL, DEMO_PASSWORD))

    def test_no_demo_account_unless_requested(self):
        self.assertFalse(self.store.authenticate(DEMO_EMAIL, DEMO_PASSWORD))


if __name__ == "__main__":
    unittest.main()
