import unittest

from auth import LoginAttemptTracker


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class LoginAttemptTrackerTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.tracker = LoginAttemptTracker(max_attempts=3, lockout_seconds=30,
                                           clock=self.clock)

    def test_not_locked_at_start(self):
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 0)
        self.assertEqual(self.tracker.attempts_left("a@b.com"), 3)

    def test_locks_on_third_failure_not_before(self):
        self.assertFalse(self.tracker.record_failure("a@b.com"))
        self.assertFalse(self.tracker.record_failure("a@b.com"))
        self.assertEqual(self.tracker.attempts_left("a@b.com"), 1)
        self.assertTrue(self.tracker.record_failure("a@b.com"))
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 30)

    def test_remaining_time_counts_down(self):
        for _ in range(3):
            self.tracker.record_failure("a@b.com")
        self.clock.advance(10)
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 20)
        self.clock.advance(10.5)
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 10)

    def test_unlocks_after_lockout_period(self):
        for _ in range(3):
            self.tracker.record_failure("a@b.com")
        self.clock.advance(30)
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 0)
        self.assertEqual(self.tracker.attempts_left("a@b.com"), 3)

    def test_failures_while_locked_do_not_extend_the_lock(self):
        for _ in range(3):
            self.tracker.record_failure("a@b.com")
        self.clock.advance(20)
        self.assertTrue(self.tracker.record_failure("a@b.com"))
        self.assertEqual(self.tracker.lockout_remaining("a@b.com"), 10)

    def test_success_resets_the_counter(self):
        self.tracker.record_failure("a@b.com")
        self.tracker.record_failure("a@b.com")
        self.tracker.record_success("a@b.com")
        self.assertEqual(self.tracker.attempts_left("a@b.com"), 3)
        self.assertFalse(self.tracker.record_failure("a@b.com"))

    def test_emails_are_tracked_separately(self):
        for _ in range(3):
            self.tracker.record_failure("a@b.com")
        self.assertEqual(self.tracker.lockout_remaining("other@b.com"), 0)
        self.assertEqual(self.tracker.attempts_left("other@b.com"), 3)

    def test_email_matching_ignores_case_and_spaces(self):
        self.tracker.record_failure("A@B.com")
        self.tracker.record_failure(" a@b.com ")
        self.assertTrue(self.tracker.record_failure("a@b.COM"))
        self.assertGreater(self.tracker.lockout_remaining("a@b.com"), 0)


if __name__ == "__main__":
    unittest.main()
