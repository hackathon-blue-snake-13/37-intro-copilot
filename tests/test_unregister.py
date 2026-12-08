import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(
            activities,
            {"Chess Club": {
                "description": "Chess",
                "schedule": "Friday",
                "max_participants": 4,
                "participants": ["one@example.com", "two@example.com", "one@example.com"],
            }},
            clear=True,
        )
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "one@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["two@example.com"],
        )

    def test_unregister_missing_participant_or_activity(self):
        for activity, email in [
            ("Chess Club", "missing@example.com"),
            ("Missing Club", "one@example.com"),
        ]:
            with self.subTest(activity=activity):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["one@example.com", "two@example.com", "one@example.com"],
        )

    def test_signup_is_visible_in_subsequent_activity_fetch(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "new@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "new@example.com",
            self.client.get("/activities").json()["Chess Club"]["participants"],
        )


if __name__ == "__main__":
    unittest.main()
