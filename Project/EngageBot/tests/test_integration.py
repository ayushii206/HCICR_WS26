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
                "TOPIC_SELECTION",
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
            ["robotics", "detailed", "plenty", "yes"],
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
            ["painting", "brief", "short", "yes", "realistic"],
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
            ["history", "brief", "short", "yes"],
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




class HierarchicalRecommendationTests(unittest.TestCase):

    def run_topic_scenario(self, responses):

        robot = MockBehavior()
        visitor_responses = iter(responses)
        observations = []

        def observe(started_at):
            observations.append(started_at)

            return {
                "gaze": "Toward Robot",
                "response": "Responsive",
                "duration": "Long"
            }

        controller = InteractionController(
            behavior=robot,
            wait_for_visitor=lambda: True,
            observe_engagement=observe,
            read=lambda prompt: next(visitor_responses)
        )

        result = controller.run()

        self.assertEqual(controller.state, "COMPLETE")
        self.assertEqual(robot.events[-1][0], "wave")
        self.assertIsNone(next(visitor_responses, None))

        return result, controller, robot, observations

    def test_alternative_topic(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "history", "brief", "short",
                "no", "yes"
            ])
        )

        self.assertEqual(result["exhibit"], "History")
        self.assertEqual(result["topic"], "Medieval history")
        self.assertEqual(result["topic_status"], "accepted")
        self.assertEqual(result["behavior"], "Continue")
        self.assertEqual(len(observations), 1)
        self.assertNotIn("REFINING", controller.state_history)

    def test_alternative_exhibit(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "history", "brief", "short",
                "no", "no", "technology", "yes"
            ])
        )

        self.assertEqual(result["exhibit"], "Technology")
        self.assertEqual(result["topic"], "Robotics and AI")

        self.assertEqual(
            result["preferences"]["interest"], "Technology"
        )

        self.assertAlmostEqual(
            result["recommendation_probabilities"]["Technology"],
            0.6486486486,
            places=5
        )

        self.assertIn("REFINING", controller.state_history)

        self.assertEqual(
            controller.state_history.count("RECOMMENDING"), 2
        )

    def test_rejected_exhibit_not_repeated(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "history", "brief", "short",
                "no", "no",
                "history", "art", "yes"
            ])
        )

        self.assertEqual(result["exhibit"], "Art")
        self.assertEqual(result["topic"], "Paintings")

        self.assertEqual(
            controller.state_history.count("RECOMMENDING"), 2
        )

        history_offers = [
            text for gesture, text in robot.events
            if "Would you like to learn about Ancient civilizations"
            in text
        ]

        self.assertEqual(len(history_offers), 1)

    def test_visitor_stops(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "history", "brief", "short", "stop"
            ])
        )

        self.assertEqual(result["outcome"], "declined")
        self.assertIsNone(result["topic"])
        self.assertIsNone(result["engagement"])
        self.assertEqual(len(observations), 0)

    def test_all_exhibits_rejected(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "history", "brief", "short",
                "no", "no", "technology",
                "no", "no", "art",
                "no", "no"
            ])
        )

        self.assertEqual(result["outcome"], "declined")
        self.assertIsNone(result["exhibit"])

        self.assertEqual(
            controller.state_history.count("RECOMMENDING"), 3
        )

        self.assertEqual(len(observations), 0)

    def test_invalid_and_abusive_topic_response(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "technology", "brief", "short",
                "maybe", "you are stupid", "yes"
            ])
        )

        self.assertEqual(result["topic"], "Robotics and AI")
        self.assertEqual(result["topic_status"], "accepted")

        offers = [
            text for gesture, text in robot.events
            if "Would you like to learn about Robotics and AI"
            in text
        ]

        self.assertEqual(len(offers), 3)

        from language_filter import LanguageFilter

        self.assertIn(
            LanguageFilter.polite_response(),
            [text for gesture, text in robot.events]
        )

    def test_unconfirmed_topic(self):

        result, controller, robot, observations = (
            self.run_topic_scenario([
                "technology", "detailed", "long", ""
            ])
        )

        self.assertEqual(result["topic_status"], "unconfirmed")
        self.assertEqual(result["topic"], "Robotics and AI")
        self.assertEqual(len(observations), 1)

        spoken_text = [
            text for gesture, text in robot.events
        ]

        topic = InteractionController.EXHIBITS["Technology"][0]

        self.assertIn(topic["brief"], spoken_text)
        self.assertNotIn(topic["detailed"], spoken_text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
