"""Controlled integration tests for EngageBot."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from interaction_controller import InteractionController


class MockBehavior:
    """Record robot behavior calls without launching simulation."""

    def __init__(self):
        self.events = []

    def perform(self, text, gesture="none"):
        self.events.append((gesture, text))
        print(f"[Mock Pepper: {gesture}] {text}")

    def greet(self):
        self.perform("Welcome to the museum!", "wave")

    def explain(self, text):
        self.perform(text, "present")

    def farewell(self):
        self.perform("Thank you. Goodbye!", "wave")


class IntegrationTests(unittest.TestCase):

    def run_scenario(
        self,
        responses,
        evidence,
        expected_exhibit,
        expected_action
    ):
        robot = MockBehavior()
        visitor_responses = iter(responses)

        controller = InteractionController(
            behavior=robot,
            wait_for_visitor=lambda: True,
            observe_engagement=lambda started_at: evidence,
            read=lambda prompt: next(visitor_responses)
        )

        result = controller.run()

        self.assertEqual(
            result["exhibit"],
            expected_exhibit
        )

        self.assertEqual(
            result["behavior"],
            expected_action
        )

        self.assertEqual(
            controller.state_history,
            [
                "WAITING",
                "GREETING",
                "PREFERENCES",
                "RECOMMENDING",
                "EXPLAINING",
                "ADAPTING",
                "FAREWELL",
                "COMPLETE"
            ]
        )

        self.assertEqual(robot.events[0][0], "wave")
        self.assertEqual(robot.events[-1][0], "wave")

        self.assertTrue(
            any(
                gesture == "present"
                for gesture, text in robot.events
            )
        )

        return result, robot.events

    def test_high_engagement(self):
        self.run_scenario(
            ["robotics", "detailed", "plenty"],
            {
                "gaze": "Toward Robot",
                "response": "Responsive",
                "duration": "Long"
            },
            "Technology",
            "Continue"
        )

    def test_medium_engagement(self):
        self.run_scenario(
            ["painting", "brief", "short", "Paintings"],
            {
                "gaze": "Away",
                "response": "Responsive",
                "duration": "Short"
            },
            "Art",
            "Ask Question"
        )

    def test_low_engagement(self):
        result, events = self.run_scenario(
            ["history", "brief", "short"],
            {
                "gaze": "Away",
                "response": "Unresponsive",
                "duration": "Short"
            },
            "History",
            "Shorten Explanation"
        )

        self.assertTrue(
            any(
                "keep the explanation brief" in text
                for gesture, text in events
            )
        )

    def test_no_visitor(self):
        robot = MockBehavior()

        controller = InteractionController(
            behavior=robot,
            wait_for_visitor=lambda: False,
            observe_engagement=lambda started_at: {}
        )

        self.assertIsNone(controller.run())
        self.assertEqual(controller.state, "ABORTED")
        self.assertEqual(robot.events, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
