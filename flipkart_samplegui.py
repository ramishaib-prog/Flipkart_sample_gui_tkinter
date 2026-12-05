"""Flipkart-style login screen built with Tkinter.

Run with:  python flipkart_samplegui.py
"""
import os
import tkinter as tk
from tkinter import messagebox

try:
    from PIL import Image, ImageTk
except ImportError:  # Pillow is optional: without it the app shows a text-only header.
    Image = ImageTk = None

from validation import validate_login_fields

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "assets", "flipkart_logo.png")

BG_COLOR = "#0096DC"
BUTTON_COLOR = "#FF9900"

# Demo account from the original project (replaced by real accounts in a later branch).
DEMO_EMAIL = "tonystark@gmail.com"
DEMO_PASSWORD = "12345"


def check_credentials(email, password):
    """Return True if the email/password pair matches the demo account."""
    return email == DEMO_EMAIL and password == DEMO_PASSWORD


class LoginApp:
    """The login window."""

    def __init__(self, root):
        self.root = root
        root.geometry("350x600")
        root.title("Login Form")
        root.config(bg=BG_COLOR)

        self._build_header()
        self._build_form()

    # ----- layout -----------------------------------------------------
    def _load_logo(self):
        """Return a PhotoImage for the logo, or None if it can't be loaded."""
        if Image is None or not os.path.exists(LOGO_PATH):
            return None
        try:
            resample = getattr(Image, "Resampling", Image).LANCZOS
            image = Image.open(LOGO_PATH).resize((70, 70), resample)
            return ImageTk.PhotoImage(image)
        except OSError:
            return None

    def _build_header(self):
        # Keep a reference on self, otherwise Tkinter garbage-collects the image.
        self.logo_image = self._load_logo()
        if self.logo_image is not None:
            tk.Label(self.root, image=self.logo_image, bg=BG_COLOR).pack(pady=(20, 0))
        tk.Label(self.root, text="Flipkart", font=("Verdana", 24, "bold"),
                 bg=BG_COLOR, fg="white").pack()

    def _build_form(self):
        label_font = ("Arial", 12, "bold")
        tk.Label(self.root, text="Enter Email", font=label_font,
                 bg=BG_COLOR, fg="white").pack(pady=(20, 5))
        self.email_entry = tk.Entry(self.root, width=50, font=("Arial", 12))
        self.email_entry.pack(ipady=6, pady=(1, 20))

        tk.Label(self.root, text="Enter Password", font=label_font,
                 bg=BG_COLOR, fg="white").pack(pady=(20, 4))
        self.password_entry = tk.Entry(self.root, width=50, font=("Arial", 12), show="*")
        self.password_entry.pack(ipady=6, pady=(1, 20))

        self.login_button = tk.Button(self.root, text="Login", font=label_font,
                                      bg=BUTTON_COLOR, fg="white", width=20,
                                      command=self.handle_login)
        self.login_button.pack(pady=(20, 10))

    # ----- behaviour --------------------------------------------------
    def handle_login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        error = validate_login_fields(email, password)
        if error:
            messagebox.showwarning("Missing information", error)
            return

        if check_credentials(email, password):
            messagebox.showinfo("Login Successful", "Welcome back! You are now logged in.")
        else:
            messagebox.showerror("Login Failed", "Incorrect email or password. Please try again.")


def main():
    root = tk.Tk()
    LoginApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
