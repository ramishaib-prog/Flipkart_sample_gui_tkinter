"""Input-validation helpers for the login form.

These functions contain no GUI code, so they can be unit tested without
opening a Tkinter window.
"""
import re

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email):
    """Return True if `email` looks like name@domain.tld."""
    return bool(_EMAIL_PATTERN.match(email or ""))


def validate_login_fields(email, password):
    """Check the login form fields.

    Returns a user-friendly error message, or None if the fields look fine.
    """
    if not (email or "").strip():
        return "Please enter your email."
    if not password:
        return "Please enter your password."
    if not is_valid_email(email.strip()):
        return "Please enter a valid email address."
    return None


MIN_PASSWORD_LENGTH = 8


def validate_new_password(password):
    """Check a password chosen at registration.

    Returns a user-friendly error message, or None if the password is acceptable.
    """
    if len(password or "") < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return "Password must include at least one letter and one number."
    return None
