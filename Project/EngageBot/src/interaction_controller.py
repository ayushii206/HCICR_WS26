"""EngageBot: Central interaction state machine."""

import time

from dialogue_manager import DialogueManager
from language_filter import LanguageFilter
from recommendation_bn import RecommendationBN
from engagement_bn import EngagementBN


class InteractionController:
    """Coordinate perception, dialogue, inference and robot behavior."""

    EXHIBITS = {'Technology': ({'title': 'Robotics and AI',
                     'intro': 'Our technology exhibit explores robotics and '
                              'artificial intelligence.',
                     'brief': 'Discover how robots sense their environment and '
                              'make intelligent decisions.',
                     'detailed': 'Modern robots combine sensors, artificial '
                                 'intelligence and control algorithms to interact '
                                 'with humans and their surroundings.',
                     'question': 'Have you ever interacted with a robot before?'},
                    {'title': 'Space exploration',
                     'intro': 'Space exploration uses advanced technology to '
                              'investigate planets and other celestial bodies.',
                     'brief': 'Spacecraft, satellites and robotic rovers help '
                              'scientists explore our solar system.',
                     'detailed': 'Planetary rovers combine cameras, navigation '
                                 'systems and autonomous control to explore '
                                 'distant worlds.',
                     'question': 'Which planet would you most like to explore?'}),
     'Art': ({'title': 'Paintings',
              'intro': 'Paintings communicate ideas and emotions through color and '
                       'composition.',
              'brief': 'Artists use colors, shapes and perspective to express '
                       'different experiences.',
              'detailed': 'Different artistic movements use composition, light, '
                          'perspective and symbolism to communicate ideas and '
                          'cultural experiences.',
              'question': 'Do you prefer realistic or abstract paintings?'},
             {'title': 'Sculptures',
              'intro': 'Sculpture is a form of three-dimensional artistic '
                       'expression.',
              'brief': 'Sculptors create expressive forms using stone, wood and '
                       'metal.',
              'detailed': 'Sculptures communicate meaning through shape, texture, '
                          'scale and their surrounding space.',
              'question': 'Have you seen a sculpture that you particularly '
                          'liked?'}),
     'History': ({'title': 'Ancient civilizations',
                  'intro': 'Ancient civilizations reveal how early human societies '
                           'developed and flourished.',
                  'brief': 'Discover how people lived and developed societies '
                           'throughout history.',
                  'detailed': 'Historical artifacts reveal how civilizations '
                              'developed technology, established trade networks '
                              'and preserved their cultural traditions.',
                  'question': 'Are you interested in ancient civilizations?'},
                 {'title': 'Medieval history',
                  'intro': 'Medieval history explores life, culture and society '
                           'during the Middle Ages.',
                  'brief': 'Explore medieval castles, communities, trade and '
                           'everyday life.',
                  'detailed': 'Medieval societies developed complex political '
                              'systems, trade networks, distinctive architecture '
                              'and diverse cultural traditions.',
                  'question': 'Would you like to learn about medieval castles?'})}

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

    def ask_selection(self, question, options=None):
        """Collect and validate a visitor decision."""

        positive = {
            "yes", "yes please", "yeah", "yep",
            "sure", "okay", "ok", "sounds good"
        }

        negative = {
            "no", "nope", "no thanks", "no thank you",
            "not really", "not interested",
            "i am not interested", "i'm not interested"
        }

        exit_phrases = {
            "exit", "quit", "stop", "leave",
            "goodbye", "bye", "neither", "none",
            "no more", "i want to leave"
        }

        for attempt in range(3):

            self.behavior.perform(question)

            print("[Input] Enter an empty response to skip.")

            try:
                response = self.read("Visitor: ").strip()
            except EOFError:
                return "EXIT"

            if LanguageFilter.is_abusive(response):
                self.behavior.perform(
                    LanguageFilter.polite_response()
                )
                continue

            normalized = " ".join(
                response.lower().strip(" .!?").split()
            )

            if normalized in exit_phrases:
                return "EXIT"

            if not normalized:
                return "UNCONFIRMED"

            if options is None:

                if normalized in positive:
                    return "YES"

                if normalized in negative:
                    return "NO"

                self.behavior.perform(
                    "Please answer yes or no, or say stop."
                )

            else:

                if normalized in negative:
                    return "EXIT"

                words = normalized.split()

                if not any(
                    word in words for word in ("no", "not")
                ):
                    choice = self.dialogue.parse_response(
                        response, options
                    )

                    if choice is not None:
                        return choice

                self.behavior.perform(
                    "Please choose "
                    + " or ".join(options.keys())
                    + ", or say stop."
                )

        return "UNCONFIRMED"

    def select_topic(self, preferences):
        """Offer topics and refine exhibit preferences."""

        rejected_exhibits = set()

        while True:

            self.transition("RECOMMENDING")

            exhibit, probabilities = (
                self.recommendation_model.recommend(preferences)
            )

            available = [
                name for name in self.EXHIBITS
                if name not in rejected_exhibits
            ]

            if exhibit not in available:
                exhibit = max(
                    available,
                    key=lambda name: probabilities[name]
                )

            self.print_probabilities(
                "Network A - Exhibit probabilities",
                probabilities
            )

            print(f"[Recommendation] {exhibit}")

            self.transition("TOPIC_SELECTION")

            for index, content in enumerate(self.EXHIBITS[exhibit]):

                topic = content["title"]

                print(f"[Offered topic] {topic}")

                if index == 0:
                    question = (
                        f"I recommend our {exhibit.lower()} exhibit. "
                        f"Would you like to learn about {topic}?"
                    )
                else:
                    question = (
                        f"How about another topic in our "
                        f"{exhibit.lower()} exhibit? "
                        f"Would you like to explore {topic}?"
                    )

                decision = self.ask_selection(question)

                print(f"[Topic decision] {decision}")

                if decision == "YES":
                    print(f"[Accepted topic] {topic}")
                    return exhibit, content, probabilities, "accepted"

                if decision == "NO":
                    print(f"[Rejected topic] {topic}")
                    continue

                if decision == "EXIT":
                    return None, None, probabilities, "declined"

                self.behavior.perform(
                    "I can offer a short introduction."
                )

                return (
                    exhibit,
                    content,
                    probabilities,
                    "unconfirmed"
                )

            rejected_exhibits.add(exhibit)

            print(f"[Rejected exhibit] {exhibit}")

            remaining = [
                name for name in self.EXHIBITS
                if name not in rejected_exhibits
            ]

            if not remaining:
                self.behavior.perform(
                    "We have explored all available exhibit options."
                )
                return None, None, probabilities, "declined"

            self.transition("REFINING")

            interest_options = self.dialogue.QUESTIONS[0][2]

            options = {
                name: interest_options[name]
                for name in remaining
            }

            choice = self.ask_selection(
                "Perhaps you would enjoy a different exhibit. "
                "Would you prefer "
                + " or ".join(remaining)
                + ", or would you like to stop?",
                options=options
            )

            if choice in {"EXIT", "UNCONFIRMED"}:
                return None, None, probabilities, "declined"

            preferences["interest"] = choice
            self.dialogue.preferences["interest"] = choice

            print(f"[Updated interest] {choice}")
            print("[Network A] Recalculating recommendation.")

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

        exhibit, content, probabilities, topic_status = (
            self.select_topic(preferences)
        )

        if content is None:

            self.transition("FAREWELL")
            self.behavior.farewell()
            self.transition("COMPLETE")

            return {
                "preferences": preferences,
                "exhibit": None,
                "topic": None,
                "topic_status": "declined",
                "recommendation_probabilities": probabilities,
                "engagement": None,
                "behavior": None,
                "outcome": "declined"
            }

        self.transition("EXPLAINING")

        self.behavior.explain(content["intro"])

        self.behavior.perform(
            "Have you heard about this topic before?",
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
                and topic_status == "accepted"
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
            "topic": content["title"],
            "topic_status": topic_status,
            "outcome": "completed",
            "recommendation_probabilities": probabilities,
            "engagement": adaptation["engagement"],
            "behavior": action
        }
