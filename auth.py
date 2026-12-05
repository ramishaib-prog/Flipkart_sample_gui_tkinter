"""Account storage and authentication.

Passwords are never stored in plain text. Each one is salted and hashed with
PBKDF2-HMAC-SHA256 (from Python's standard library) and saved in a JSON file.
This module has no GUI code, so it can be unit tested on its own.
"""
import hashlib
import hmac
import json
import os
import secrets

from validation import is_valid_email, validate_new_password

PBKDF2_ITERATIONS = 200_000
DEFAULT_USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")

# Demo account from the original project, created the first time the app runs.
DEMO_EMAIL = "tonystark@gmail.com"
DEMO_PASSWORD = "12345"


class AuthError(Exception):
    """Raised for problems the user can understand (bad input, duplicate account...)."""


def hash_password(password, salt=None, iterations=PBKDF2_ITERATIONS):
    """Return a dict holding the salt, hash and iteration count for `password`."""
    if salt is None:
        salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return {"salt": salt.hex(), "hash": digest.hex(), "iterations": iterations}


def verify_password(password, record):
    """Return True if `password` matches a record made by hash_password()."""
    salt = bytes.fromhex(record["salt"])
    expected = bytes.fromhex(record["hash"])
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,
                                 record["iterations"])
    return hmac.compare_digest(digest, expected)


def normalize_email(email):
    return (email or "").strip().lower()


class UserStore:
    """Keeps registered users in a JSON file on disk."""

    def __init__(self, path=DEFAULT_USERS_FILE, seed_demo=False):
        self.path = path
        self._users = {}
        file_existed = os.path.exists(path)
        self._load()
        if seed_demo and not file_existed:
            # Keep the original project's demo login working on first run.
            self._users[DEMO_EMAIL] = hash_password(DEMO_PASSWORD)
            self._save()

    def _load(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as err:
            raise AuthError(f"Could not read the user file ({self.path}).") from err
        if not isinstance(data, dict):
            raise AuthError(f"The user file ({self.path}) has an unexpected format.")
        self._users = data

    def _save(self):
        # Write to a temporary file first so a crash can't leave a half-written file.
        tmp_path = self.path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(self._users, f, indent=2)
        os.replace(tmp_path, self.path)

    def register(self, email, password):
        """Create a new account. Raises AuthError with a friendly message on failure."""
        email = normalize_email(email)
        if not is_valid_email(email):
            raise AuthError("Please enter a valid email address.")
        problem = validate_new_password(password)
        if problem:
            raise AuthError(problem)
        if email in self._users:
            raise AuthError("An account with that email already exists.")
        self._users[email] = hash_password(password)
        self._save()

    def authenticate(self, email, password):
        """Return True if the email/password pair belongs to a registered user."""
        record = self._users.get(normalize_email(email))
        if record is None:
            return False
        return verify_password(password, record)
