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

from auth import AuthError, LoginAttemptTracker, UserStore
from validation import validate_login_fields

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "assets", "flipkart_logo.png")

BG_COLOR = "#0096DC"
BUTTON_COLOR = "#FF9900"
ERROR_COLOR = "#FFF176"    # bright yellow reads well on the blue background
SUCCESS_COLOR = "#C8E6C9"
LABEL_FONT = ("Arial", 12, "bold")


def make_checkbutton(parent, text, variable, command):
    """A 'Show password' checkbox styled for the blue background."""
    return tk.Checkbutton(parent, text=text, variable=variable, command=command,
                          bg=BG_COLOR, fg="white", selectcolor="#005f8a",
                          activebackground=BG_COLOR, activeforeground="white",
                          font=("Arial", 10))


class LoginApp:
    """The login window."""

    def __init__(self, root, store=None, tracker=None):
        self.root = root
        self.store = store if store is not None else UserStore(seed_demo=True)
        self.tracker = tracker if tracker is not None else LoginAttemptTracker()
        root.geometry("350x680")
        root.title("Login Form")
        root.config(bg=BG_COLOR)

        self._build_header()
        self._build_form()
        root.bind("<Return>", lambda event: self.handle_login())
        self.email_entry.focus_set()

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
        tk.Label(self.root, text="Enter Email", font=LABEL_FONT,
                 bg=BG_COLOR, fg="white").pack(pady=(20, 5))
        self.email_entry = tk.Entry(self.root, width=50, font=("Arial", 12))
        self.email_entry.pack(ipady=6, pady=(1, 15))

        tk.Label(self.root, text="Enter Password", font=LABEL_FONT,
                 bg=BG_COLOR, fg="white").pack(pady=(15, 4))
        self.password_entry = tk.Entry(self.root, width=50, font=("Arial", 12), show="*")
        self.password_entry.pack(ipady=6, pady=(1, 5))

        self.show_password = tk.BooleanVar(value=False)
        make_checkbutton(self.root, "Show password", self.show_password,
                         self.toggle_password).pack()

        # Messages (errors, lockout countdown, success) appear here instead of in pop-ups.
        self.status_label = tk.Label(self.root, text="", font=("Arial", 10, "bold"),
                                     bg=BG_COLOR, fg=ERROR_COLOR, wraplength=300,
                                     height=3)
        self.status_label.pack(pady=(10, 0))

        self.login_button = tk.Button(self.root, text="Login", font=LABEL_FONT,
                                      bg=BUTTON_COLOR, fg="white", width=20,
                                      command=self.handle_login)
        self.login_button.pack(pady=(10, 10))

        tk.Button(self.root, text="Create Account", font=("Arial", 11),
                  bg=BG_COLOR, fg="white", bd=0, activebackground=BG_COLOR,
                  activeforeground="white", cursor="hand2",
                  command=self.open_register_window).pack(pady=(5, 0))

    # ----- behaviour --------------------------------------------------
    def toggle_password(self):
        self.password_entry.config(show="" if self.show_password.get() else "*")

    def show_status(self, message, color=ERROR_COLOR):
        self.status_label.config(text=message, fg=color)

    def handle_login(self):
        if str(self.login_button["state"]) == "disabled":
            return  # still locked out (Enter key can fire while the button is disabled)

        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        remaining = self.tracker.lockout_remaining(email)
        if remaining > 0:
            self.start_lockout_countdown(email)
            return

        error = validate_login_fields(email, password)
        if error:
            self.show_status(error)
            return

        if self.store.authenticate(email, password):
            self.tracker.record_success(email)
            self.show_status("Login successful!", SUCCESS_COLOR)
            messagebox.showinfo("Login Successful", "Welcome back! You are now logged in.")
            self.password_entry.delete(0, tk.END)
            return

        if self.tracker.record_failure(email):
            self.start_lockout_countdown(email)
        else:
            left = self.tracker.attempts_left(email)
            plural = "attempt" if left == 1 else "attempts"
            self.show_status(f"Incorrect email or password. {left} {plural} left.")

    def start_lockout_countdown(self, email):
        """Disable the Login button and tick the countdown once per second."""
        remaining = self.tracker.lockout_remaining(email)
        if remaining > 0:
            self.login_button.config(state="disabled")
            self.show_status(f"Too many failed attempts. Try again in {remaining} seconds.")
            self.root.after(1000, lambda: self.start_lockout_countdown(email))
        else:
            self.login_button.config(state="normal")
            self.show_status("You can try logging in again.", SUCCESS_COLOR)

    def open_register_window(self):
        RegisterWindow(self)

    def on_account_created(self, email):
        """Called by the register window after a successful sign-up."""
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, email)
        self.password_entry.delete(0, tk.END)
        self.password_entry.focus_set()
        self.show_status("Account created. You can now log in.", SUCCESS_COLOR)


class RegisterWindow(tk.Toplevel):
    """A pop-up window for creating a new account."""

    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("Create Account")
        self.geometry("350x520")
        self.config(bg=BG_COLOR)
        self.resizable(False, False)
        self.transient(app.root)

        tk.Label(self, text="Create Account", font=("Verdana", 18, "bold"),
                 bg=BG_COLOR, fg="white").pack(pady=(20, 10))

        tk.Label(self, text="Email", font=LABEL_FONT, bg=BG_COLOR, fg="white").pack(pady=(10, 4))
        self.email_entry = tk.Entry(self, width=50, font=("Arial", 12))
        self.email_entry.pack(ipady=6)

        tk.Label(self, text="Password (8+ characters, letters and numbers)",
                 font=("Arial", 10, "bold"), bg=BG_COLOR, fg="white").pack(pady=(14, 4))
        self.password_entry = tk.Entry(self, width=50, font=("Arial", 12), show="*")
        self.password_entry.pack(ipady=6)

        tk.Label(self, text="Confirm Password", font=LABEL_FONT,
                 bg=BG_COLOR, fg="white").pack(pady=(14, 4))
        self.confirm_entry = tk.Entry(self, width=50, font=("Arial", 12), show="*")
        self.confirm_entry.pack(ipady=6)

        self.show_password = tk.BooleanVar(value=False)
        make_checkbutton(self, "Show passwords", self.show_password,
                         self.toggle_passwords).pack(pady=(6, 0))

        self.status_label = tk.Label(self, text="", font=("Arial", 10, "bold"),
                                     bg=BG_COLOR, fg=ERROR_COLOR, wraplength=300, height=2)
        self.status_label.pack(pady=(6, 0))

        tk.Button(self, text="Create Account", font=LABEL_FONT, bg=BUTTON_COLOR,
                  fg="white", width=20, command=self.submit).pack(pady=(6, 8))
        tk.Button(self, text="Cancel", font=("Arial", 11), bg=BG_COLOR, fg="white",
                  bd=0, activebackground=BG_COLOR, activeforeground="white",
                  command=self.destroy).pack()

        self.bind("<Return>", lambda event: self.submit())
        self.email_entry.focus_set()

    def toggle_passwords(self):
        show = "" if self.show_password.get() else "*"
        self.password_entry.config(show=show)
        self.confirm_entry.config(show=show)

    def submit(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if password != confirm:
            self.status_label.config(text="The two passwords do not match.")
            return
        try:
            self.app.store.register(email, password)
        except AuthError as err:
            self.status_label.config(text=str(err))
            return

        self.app.on_account_created(email)
        self.destroy()


def main():
    root = tk.Tk()
    try:
        LoginApp(root)
    except AuthError as err:
        messagebox.showerror("Startup problem", str(err))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
