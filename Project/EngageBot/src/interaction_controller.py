"""EngageBot: Central interaction state machine."""

import time

from dialogue_manager import DialogueManager
from language_filter import LanguageFilter
from recommendation_bn import RecommendationBN
from engagement_bn import EngagementBN


class InteractionController:
    """Coordinate perception, dialogue, inference and robot behavior."""

    EXHIBITS = {
        "Technology": {
            "intro": (
                "Our technology exhibit explores robotics "
                "and artificial intelligence."
            ),
            "brief": (
                "Discover how robots sense their environment "
                "and make intelligent decisions."
            ),
            "detailed": (
                "Modern robots combine sensors, artificial "
                "intelligence and control algorithms to "
                "interact with humans and their surroundings."
            ),
            "question": (
                "Have you ever interacted with a robot before?"
            )
        },
        "Art": {
            "intro": (
                "Our art exhibit explores creativity "
                "through paintings and sculptures."
            ),
            "brief": (
                "Discover how artists express emotions "
                "through colors, shapes and materials."
            ),
            "detailed": (
                "Different artistic movements use composition, "
                "light, perspective and symbolism to communicate "
                "ideas and cultural experiences."
            ),
            "question": (
                "Do you prefer paintings or sculptures?"
            )
        },
        "History": {
            "intro": (
                "Our history exhibit explores ancient "
                "civilizations and cultural heritage."
            ),
            "brief": (
                "Discover how people lived and developed "
                "societies throughout history."
            ),
            "detailed": (
                "Historical artifacts reveal how civilizations "
                "developed technology, established trade networks "
                "and preserved their cultural traditions."
            ),
            "question": (
                "Are you interested in ancient civilizations?"
            )
        }
    }

    def __init__(
        self,
        behavior,
        wait_for_visitor,
        observe_engagement,
        read=input
    ):
        self.behavior = behavior
        self.wait_for_visitor = wait_for_visitor
        self.observe_engagement = observe_engagement
        self.read = read

        self.dialogue = DialogueManager(
            speak=self.behavior.perform,
            read=self.read
        )

        self.recommendation_model = RecommendationBN()
        self.engagement_model = EngagementBN()

        self.state = "WAITING"
        self.state_history = []

    def transition(self, state):
        """Record and display interaction state transitions."""

        self.state = state
        self.state_history.append(state)

        print(f"\n[STATE] {state}", flush=True)

    @staticmethod
    def print_probabilities(title, probabilities):
        """Display Bayesian inference results."""

        print(f"\n[{title}]")

        for label, probability in probabilities.items():
            print(f"  {label:22s}: {probability:.2%}")

    def run(self):
        """Execute one complete museum visitor interaction."""

        self.state_history = []

        self.transition("WAITING")

        if not self.wait_for_visitor():
            self.transition("ABORTED")
            return None

        started_at = time.monotonic()

        self.transition("GREETING")
        self.behavior.greet()

        self.transition("PREFERENCES")
        preferences = self.dialogue.collect_preferences()

        self.transition("RECOMMENDING")

        exhibit, probabilities = (
            self.recommendation_model.recommend(preferences)
        )

        self.print_probabilities(
            "Network A - Exhibit probabilities",
            probabilities
        )

        print(f"[Recommendation] {exhibit}")

        content = self.EXHIBITS[exhibit]

        self.transition("EXPLAINING")

        self.behavior.explain(
            f"I recommend our {exhibit.lower()} exhibit. "
            + content["intro"]
        )

        self.behavior.perform(
            "Does this exhibit sound interesting to you?",
            gesture="nod"
        )

        self.transition("ADAPTING")

        evidence = self.observe_engagement(started_at)

        print(f"[Engagement evidence] {evidence}")

        adaptation = self.engagement_model.adapt(evidence)

        self.print_probabilities(
            "Network B - Engagement probabilities",
            adaptation["engagement_probabilities"]
        )

        self.print_probabilities(
            "Network B - Behavior probabilities",
            adaptation["behavior_probabilities"]
        )

        action = adaptation["behavior"]

        print(f"[Engagement] {adaptation['engagement']}")
        print(f"[Selected behavior] {action}")

        if action == "Continue":

            detailed = (
                preferences["explanation"] == "Detailed"
                and preferences["time"] == "Long"
            )

            explanation = (
                content["detailed"]
                if detailed
                else content["brief"]
            )

            self.behavior.explain(explanation)

        elif action == "Ask Question":

            self.behavior.perform(
                content["question"],
                gesture="nod"
            )

            response = self.read("Visitor: ").strip()

            if LanguageFilter.is_abusive(response):
                self.behavior.perform(
                    LanguageFilter.polite_response()
                )

            elif response:
                self.behavior.perform(
                    "Thank you for sharing your response.",
                    gesture="nod"
                )

            self.behavior.explain(content["brief"])

        elif action == "Shorten Explanation":

            self.behavior.explain(
                "I will keep the explanation brief. "
                + content["brief"]
            )

        self.transition("FAREWELL")
        self.behavior.farewell()

        self.transition("COMPLETE")

        return {
            "preferences": preferences,
            "exhibit": exhibit,
            "recommendation_probabilities": probabilities,
            "engagement": adaptation["engagement"],
            "behavior": action
        }
