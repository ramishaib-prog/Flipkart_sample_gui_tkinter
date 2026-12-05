# Flipkart Login GUI (Improved Fork)

A Flipkart-style desktop login screen built with Python, Tkinter and Pillow.
This repository is my fork of an existing project, extended for my IS 450 final project
(improve an existing public Python repository using a Git/GitHub workflow).

- **Original project:** Flipkart_sample_gui_tkinter by ranvirw18
- **Upstream repository:** https://github.com/ranvirw18/Flipkart_sample_gui_tkinter
- **Original license:** MIT (see the upstream repository). All credit for the original design goes to its author.

## What the original project did

The upstream app was a single script (`flipkart_samplegui.py`) that opened a 350x600 window with a logo,
an email box, a masked password box and a Login button. It compared the input with one hardcoded email and
password (`tonystark@gmail.com` / `12345`) and showed a success or error pop-up.

I found several problems when I explored it:

- The script loaded `flipk1.png`, which was not in the repository, so the app crashed on startup.
- The pop-ups received a single string, so they showed a title with an empty message.
- The password was hardcoded in plain text and printed to the console.
- There was no check for empty fields, no Enter-key support, no tests, and all code was in global scope.

## Improvements I implemented

Each improvement was developed on its own feature branch and merged into `main` with a pull request.

### 1. Bug fixes and code restructuring (`feature/fix-and-refactor`)
- Added `assets/flipkart_logo.png` (a generic placeholder logo I generated, not the official Flipkart logo) and load it
  by path, so it works from any folder. If the image or Pillow is missing, the app falls back to a text header instead of crashing.
- Pop-ups now have both a title and a message, and the password is no longer printed.
- Empty or badly formatted fields are caught before logging in.
- Moved the code into a `LoginApp` class with a `main()` entry point.
- Added `validation.py` (input checks with no GUI code) and unit tests for it.

### 2. Real accounts with hashed passwords (`feature/authentication`)
- New `auth.py` stores accounts in a local `users.json` file. Passwords are salted and hashed with PBKDF2-HMAC-SHA256
  (200,000 iterations) from Python's standard library. Plain-text passwords are never saved.
- New **Create Account** window with email, password and confirm-password fields. Passwords must be 8+ characters
  with at least one letter and one number, and duplicate emails are rejected.
- The original demo login (`tonystark@gmail.com` / `12345`) is created automatically the first time the app runs,
  so the original behavior still works.
- Unit tests for hashing, registration, authentication and saving to disk.

### 3. Usability and security features (`feature/login-usability-lockout`)
- **Show password** checkbox on the login and register screens.
- **Press Enter** to log in or create an account.
- Errors and status messages appear **on the window** instead of in pop-ups.
- **Lockout:** after 3 failed attempts for an email, the Login button is disabled for 30 seconds with a live countdown.
  The lockout logic (`LoginAttemptTracker` in `auth.py`) uses a replaceable clock so it can be tested without waiting.
- Unit tests for the lockout rules.

### Differences from my Part 1 proposal
The three improvements are the ones I proposed. Two small changes: I put the input checks in a separate `validation.py`
file so they could be unit tested without a GUI, and `users.json` is created when the app first runs (and is listed in
`.gitignore`) rather than being committed to the repository.

## Installation and running

You need Python 3.8 or newer. Tkinter ships with Python on Windows and macOS.

```bash
git clone https://github.com/ramishaib-prog/Flipkart_sample_gui_tkinter.git
cd Flipkart_sample_gui_tkinter
pip install pillow
python flipkart_samplegui.py
```

On Linux, if Tkinter is missing: `sudo apt-get install python3-tk`.
On macOS, use `python3` and `pip3` if `python` is not found.

**Try it:**
- Log in with the demo account `tonystark@gmail.com` / `12345`, or click **Create Account** to make your own.
- Enter a wrong password three times to see the 30-second lockout.

## Testing

### Automated tests
Run from the project folder:

```bash
python -m unittest discover -v
```

There are 36 unit tests in `tests/`:

| File | What it covers |
|---|---|
| `test_validation.py` | email format checks, login field checks, new-password rules |
| `test_auth.py` | password hashing and salting, register/log in, duplicate and weak-password rejection, saving between runs, corrupt file handling, demo account seeding |
| `test_lockout.py` | lockout after 3 failures, countdown, unlocking, reset on success, separate tracking per email, case-insensitive emails |

All 36 tests passed when I ran them.

### Manual GUI test cases
The Tkinter window itself is not covered by automated tests, so I check it by hand using these cases:

| # | Steps | Expected result |
|---|---|---|
| 1 | Start the app | Window opens with the logo and the "Flipkart" heading, no crash |
| 2 | Click Login with both fields empty | On-screen message asks for the email |
| 3 | Enter `abc` as the email and a password, then Login | "Please enter a valid email address." |
| 4 | Log in with `tonystark@gmail.com` / `12345` | "Login successful" message and a welcome pop-up |
| 5 | Enter a wrong password once | "Incorrect email or password. 2 attempts left." |
| 6 | Enter a wrong password three times | Login button disabled, 30-second countdown, then it is enabled again |
| 7 | Tick "Show password" | Password becomes readable; unticking hides it again |
| 8 | Press Enter in the password box | Same as clicking Login |
| 9 | Create Account with mismatched passwords | "The two passwords do not match." |
| 10 | Create Account with a weak password (`short`) | Message about the 8-character minimum |
| 11 | Create Account with a valid email and password | Window closes and the email is filled into the login form |
| 12 | Log in with the new account, then restart the app and log in again | Both logins work (accounts are saved) |
| 13 | Create Account with an email that already exists | "An account with that email already exists." |

### Known limitations
- Accounts are stored in a local JSON file. This is suitable for a class project, not for a real production system.
- Lockouts are kept in memory, so closing and reopening the app resets them.
- There is no "forgot password" feature and emails are not verified.
- The logo is a generic placeholder, not Flipkart's trademarked logo.
- The Tkinter interface has no automated tests; it is checked with the manual cases above.
- The look of the "Show password" checkbox can vary slightly between Windows, macOS and Linux.

## Project structure

```
.
├── flipkart_samplegui.py     # Tkinter interface (LoginApp, RegisterWindow)
├── auth.py                   # password hashing, UserStore, LoginAttemptTracker
├── validation.py             # input validation helpers
├── assets/flipkart_logo.png  # placeholder logo
├── tests/                    # unit tests
├── users.json                # created on first run (ignored by Git)
└── README.md
```

## Use of generative AI

I used **Claude (an AI assistant made by Anthropic)** to help with this project. Specifically, Claude:

- helped me understand the original script and find its problems (missing image, blank pop-ups, plain-text password);
- wrote the first drafts of the code for all three improvements, including `auth.py`, `validation.py`, the Create Account window and the lockout logic;
- wrote the first drafts of the unit tests, a placeholder logo, and this README.

How I kept this responsible:

- I chose the repository and the three improvements for my Part 1 proposal, and the code follows that plan.
- I did not trust the AI-written code blindly. I ran the unit tests, ran the app, and went through the manual test cases above.
- Passwords are hashed with Python's standard library rather than a custom scheme, and the README states the limitations honestly.
- Each improvement lives on its own branch and was merged through a pull request, so every change is visible in the Git history.
- I wrote the commit messages and pull request descriptions to describe what each change does.

## Reflection

The biggest lesson was how much there is to notice in a project that "works" on the author's machine. The original app
needed a file that was never uploaded, and its pop-ups were silently blank. Reading code I did not write before changing it
made me see why a README and a clear project structure matter.

Splitting the work into separate modules made testing much easier. Because the password hashing and the lockout rules
live in `auth.py` and not in the GUI code, I could test them in milliseconds, and the lockout test uses a fake clock
instead of waiting 30 seconds. Testing the window itself was harder, which is why those checks are manual.

Using AI sped up the first drafts, but it did not replace checking the work. I still had to run the code, confirm that the
behavior matched what the README claims, and understand it well enough to explain it in my video. If I did this again,
I would write the test cases first and then ask the AI to help make them pass.
