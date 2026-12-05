import unittest

from validation import is_valid_email, validate_login_fields, validate_new_password


class IsValidEmailTests(unittest.TestCase):
    def test_accepts_normal_addresses(self):
        for email in ["tonystark@gmail.com", "a.b+c@sub.example.org", "x@y.co"]:
            with self.subTest(email=email):
                self.assertTrue(is_valid_email(email))

    def test_rejects_bad_addresses(self):
        for email in ["", "plainaddress", "@no-name.com", "no-at.com",
                      "two@@signs.com", "spaces in@mail.com", "missing@tld", None]:
            with self.subTest(email=email):
                self.assertFalse(is_valid_email(email))


class ValidateLoginFieldsTests(unittest.TestCase):
    def test_valid_fields_return_none(self):
        self.assertIsNone(validate_login_fields("tonystark@gmail.com", "12345"))

    def test_empty_email(self):
        self.assertEqual(validate_login_fields("", "pw"), "Please enter your email.")

    def test_whitespace_only_email_counts_as_empty(self):
        self.assertEqual(validate_login_fields("   ", "pw"), "Please enter your email.")

    def test_empty_password(self):
        self.assertEqual(validate_login_fields("a@b.com", ""), "Please enter your password.")

    def test_malformed_email(self):
        self.assertEqual(validate_login_fields("not-an-email", "pw"),
                         "Please enter a valid email address.")


class ValidateNewPasswordTests(unittest.TestCase):
    def test_good_password(self):
        self.assertIsNone(validate_new_password("hunter22!"))

    def test_too_short(self):
        self.assertIn("at least 8", validate_new_password("abc123"))

    def test_needs_a_number(self):
        self.assertIn("letter and one number", validate_new_password("onlyletters"))

    def test_needs_a_letter(self):
        self.assertIn("letter and one number", validate_new_password("12345678"))

    def test_none_is_rejected(self):
        self.assertIsNotNone(validate_new_password(None))


if __name__ == "__main__":
    unittest.main()
