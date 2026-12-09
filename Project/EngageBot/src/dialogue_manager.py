"""EngageBot: Museum visitor preference dialogue."""

import re

from language_filter import LanguageFilter


class DialogueManager:
    """Collect and validate preferences through dialogue."""

    QUESTIONS = [
        (
            "interest",
            "Are you interested in technology, art, or history?",
            {
                "Technology": {
                    "technology", "tech", "robotics",
                    "robots", "robot", "science", "ai"
                },
                "Art": {
                    "art", "painting", "paintings",
                    "sculpture", "sculptures"
                },
                "History": {
                    "history", "historical", "ancient",
                    "civilization", "civilizations"
                }
            }
        ),
        (
            "explanation",
            "Would you prefer a brief or detailed explanation?",
            {
                "Brief": {
                    "brief", "short", "quick", "summary"
                },
                "Detailed": {
                    "detailed", "detail", "full",
                    "thorough", "long"
                }
            }
        ),
        (
            "time",
            "Do you have a short amount of time or plenty of time?",
            {
                "Short": {
                    "short", "little", "limited",
                    "quick", "few", "hurry"
                },
                "Long": {
                    "long", "plenty", "lots",
                    "enough", "relaxed"
                }
            }
        )
    ]

    def __init__(self, speak=None, read=input):
        self.speak = speak or self.console_speak
        self.read = read
        self.preferences = {}

    @staticmethod
    def console_speak(text, gesture="none"):
        print(f"[EngageBot] {text}")

    @staticmethod
    def parse_response(response, options):
        """Map unambiguous keywords to a preference."""

        words = set(re.findall(
            r"[a-z]+", response.lower()
        ))

        matches = [
            label
            for label, keywords in options.items()
            if words & keywords
        ]

        if len(matches) == 1:
            return matches[0]

        return None

    def collect_preferences(self):
        """Collect all evidence required by Network A."""

        self.preferences = {}

        for key, question, options in self.QUESTIONS:

            while True:
                self.speak(question, gesture="none")

                response = self.read("Visitor: ").strip()

                if LanguageFilter.is_abusive(response):
                    self.speak(
                        LanguageFilter.polite_response(),
                        gesture="none"
                    )
                    continue

                preference = self.parse_response(
                    response, options
                )

                if preference is None:
                    self.speak(
                        "Sorry, I did not understand. "
                        "Please choose one of: "
                        + ", ".join(options.keys()) + ".",
                        gesture="none"
                    )
                    continue

                self.preferences[key] = preference

                self.speak(
                    f"Thank you. I have noted "
                    f"your preference: {preference}.",
                    gesture="nod"
                )

                break

        return self.preferences.copy()


def main():
    """Demonstrate preference collection without simulation."""

    print("=" * 50)
    print("EngageBot - Museum Dialogue Demonstration")
    print("Every visitor, a unique experience.")
    print("=" * 50)

    dialogue = DialogueManager()
    preferences = dialogue.collect_preferences()

    print("\nCOLLECTED BAYESIAN EVIDENCE")

    for key, value in preferences.items():
        print(f"{key:15s}: {value}")

    print("\nDIALOGUE COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
