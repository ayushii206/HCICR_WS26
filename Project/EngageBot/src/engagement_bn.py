"""EngageBot: Bayesian Network B for engagement-aware adaptation."""

from itertools import product
from math import isclose

import pyagrum as gum


class EngagementBN:
    """Infer visitor engagement and suitable adaptive behavior."""

    GAZES = ("Toward Robot", "Away")
    RESPONSES = ("Responsive", "Unresponsive")
    DURATIONS = ("Short", "Long")

    LEVELS = ("High", "Medium", "Low")

    BEHAVIORS = (
        "Continue",
        "Ask Question",
        "Shorten Explanation"
    )

    # Initial assumption-based engagement probabilities.
    # Probability order: High, Medium, Low.
    ENGAGEMENT_CPT = {
        ("Toward Robot", "Responsive", "Short"):
            [0.75, 0.20, 0.05],

        ("Toward Robot", "Responsive", "Long"):
            [0.85, 0.12, 0.03],

        ("Toward Robot", "Unresponsive", "Short"):
            [0.20, 0.55, 0.25],

        ("Toward Robot", "Unresponsive", "Long"):
            [0.30, 0.55, 0.15],

        ("Away", "Responsive", "Short"):
            [0.20, 0.65, 0.15],

        ("Away", "Responsive", "Long"):
            [0.30, 0.60, 0.10],

        ("Away", "Unresponsive", "Short"):
            [0.05, 0.20, 0.75],

        ("Away", "Unresponsive", "Long"):
            [0.08, 0.27, 0.65]
    }

    # Probability order:
    # Continue, Ask Question, Shorten Explanation.
    BEHAVIOR_CPT = {
        "High": [0.85, 0.12, 0.03],
        "Medium": [0.15, 0.75, 0.10],
        "Low": [0.05, 0.15, 0.80]
    }

    def __init__(self):
        self.bn = gum.BayesNet("EngagementAdaptation")
        self.build_network()

    def build_network(self):
        """Construct the network and probability tables."""

        variables = {
            "Gaze": self.GAZES,
            "Response": self.RESPONSES,
            "Duration": self.DURATIONS,
            "Engagement": self.LEVELS,
            "Behavior": self.BEHAVIORS
        }

        for name, labels in variables.items():
            variable = gum.LabelizedVariable(name, name, 0)

            for label in labels:
                variable.addLabel(label)

            self.bn.add(variable)

        # Network structure from Milestone 1.
        self.bn.addArc("Gaze", "Engagement")
        self.bn.addArc("Response", "Engagement")
        self.bn.addArc("Duration", "Engagement")
        self.bn.addArc("Engagement", "Behavior")

        # Uniform priors before observations are available.
        self.bn.cpt("Gaze").fillWith([0.5, 0.5])
        self.bn.cpt("Response").fillWith([0.5, 0.5])
        self.bn.cpt("Duration").fillWith([0.5, 0.5])

        for evidence, probabilities in (
            self.ENGAGEMENT_CPT.items()
        ):
            gaze, response, duration = evidence

            self.bn.cpt("Engagement")[{
                "Gaze": gaze,
                "Response": response,
                "Duration": duration
            }] = probabilities

        for level, probabilities in self.BEHAVIOR_CPT.items():
            self.bn.cpt("Behavior")[{
                "Engagement": level
            }] = probabilities

    def infer(self, evidence):
        """Compute engagement and behavior posterior probabilities."""

        engine = gum.LazyPropagation(self.bn)

        # Missing observations can be omitted from evidence.
        observations = {
            key: value
            for key, value in {
                "Gaze": evidence.get("gaze"),
                "Response": evidence.get("response"),
                "Duration": evidence.get("duration")
            }.items()
            if value is not None
        }

        engine.setEvidence(observations)
        engine.makeInference()

        engagement = {
            level: float(probability)
            for level, probability in zip(
                self.LEVELS,
                engine.posterior("Engagement").tolist()
            )
        }

        behavior = {
            action: float(probability)
            for action, probability in zip(
                self.BEHAVIORS,
                engine.posterior("Behavior").tolist()
            )
        }

        return engagement, behavior

    def adapt(self, evidence):
        """Select engagement level and adaptive action."""

        engagement, behavior = self.infer(evidence)

        return {
            "engagement": max(
                engagement, key=engagement.get
            ),
            "behavior": max(
                behavior, key=behavior.get
            ),
            "engagement_probabilities": engagement,
            "behavior_probabilities": behavior
        }


def main():
    """Verify all eight complete-evidence scenarios."""

    model = EngagementBN()

    print("=" * 60)
    print("EngageBot - Bayesian Network B")
    print("Engagement-Aware Adaptation")
    print("=" * 60)

    print("\nNETWORK STRUCTURE")
    print(model.bn)

    print("\nENGAGEMENT CPT")
    print(model.bn.cpt("Engagement"))

    print("\nADAPTIVE BEHAVIOR CPT")
    print(model.bn.cpt("Behavior"))

    # Expected behavior for each gaze-response combination.
    expected_behaviors = {
        ("Toward Robot", "Responsive"): "Continue",
        ("Toward Robot", "Unresponsive"): "Ask Question",
        ("Away", "Responsive"): "Ask Question",
        ("Away", "Unresponsive"): "Shorten Explanation"
    }

    print("\nTESTING ALL 8 ENGAGEMENT SCENARIOS")

    count = 0

    for gaze, response, duration in product(
        model.GAZES,
        model.RESPONSES,
        model.DURATIONS
    ):
        evidence = {
            "gaze": gaze,
            "response": response,
            "duration": duration
        }

        result = model.adapt(evidence)

        engagement = result["engagement_probabilities"]
        behavior = result["behavior_probabilities"]

        for distribution in (engagement, behavior):
            assert isclose(
                sum(distribution.values()),
                1.0,
                abs_tol=1e-8
            )

            assert all(
                0 <= p <= 1
                for p in distribution.values()
            )

        assert result["behavior"] == expected_behaviors[
            (gaze, response)
        ]

        # Verify marginalization over engagement states.
        for index, action in enumerate(model.BEHAVIORS):
            expected_probability = sum(
                engagement[level]
                * model.BEHAVIOR_CPT[level][index]
                for level in model.LEVELS
            )

            assert isclose(
                behavior[action],
                expected_probability,
                abs_tol=1e-8
            )

        count += 1

        print(
            f"\nScenario {count}: "
            f"{gaze}, {response}, {duration}"
        )

        print("  Engagement probabilities:")

        for level, probability in engagement.items():
            print(f"    {level:10s}: {probability:.2%}")

        print("  Behavior probabilities:")

        for action, probability in behavior.items():
            print(f"    {action:22s}: {probability:.2%}")

        print(f"  Engagement: {result['engagement']}")
        print(f"  Selected behavior: {result['behavior']}")
        print("  Result: PASS")

    # Verify the influence of all three observations.
    base = {
        "gaze": "Toward Robot",
        "response": "Responsive",
        "duration": "Short"
    }

    for key, value in (
        ("gaze", "Away"),
        ("response", "Unresponsive"),
        ("duration", "Long")
    ):
        changed = dict(base, **{key: value})

        assert model.infer(base) != model.infer(changed)

        print(f"\n{key.upper()} INFLUENCE TEST PASSED")

    # Bayesian inference with incomplete observations.
    partial = model.adapt({
        "response": "Responsive"
    })

    assert isclose(
        sum(partial["behavior_probabilities"].values()),
        1.0,
        abs_tol=1e-8
    )

    print("MISSING EVIDENCE TEST PASSED")
    print("\nALL 8 ENGAGEMENT SCENARIO TESTS PASSED")


if __name__ == "__main__":
    main()
