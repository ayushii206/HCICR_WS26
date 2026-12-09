"""EngageBot: Bayesian Network A for exhibit recommendation."""

from itertools import product
from math import isclose

import pyagrum as gum


class RecommendationBN:
    """Infer exhibit suitability from visitor preferences."""

    INTERESTS = ("Technology", "Art", "History")
    TIMES = ("Short", "Long")
    EXPLANATIONS = ("Brief", "Detailed")

    EXHIBIT_PROFILES = {
        "Technology": ("Long", "Detailed"),
        "Art": ("Short", "Brief"),
        "History": ("Long", "Detailed")
    }

    def __init__(self):
        self.bn = gum.BayesNet("ExhibitRecommendation")
        self.build_network()

    def build_network(self):
        """Construct the Bayesian network and its CPTs."""

        variables = {
            "Interest": self.INTERESTS,
            "Time": self.TIMES,
            "Explanation": self.EXPLANATIONS,
            "Exhibit": self.INTERESTS
        }

        for name, labels in variables.items():
            variable = gum.LabelizedVariable(name, name, 0)

            for label in labels:
                variable.addLabel(label)

            self.bn.add(variable)

        # Network structure from the Milestone 1 proposal.
        self.bn.addArc("Interest", "Exhibit")
        self.bn.addArc("Time", "Exhibit")
        self.bn.addArc("Explanation", "Exhibit")

        # Uniform priors in the absence of visitor evidence.
        self.bn.cpt("Interest").fillWith([1/3, 1/3, 1/3])
        self.bn.cpt("Time").fillWith([0.5, 0.5])
        self.bn.cpt("Explanation").fillWith([0.5, 0.5])

        # Define all 12 conditional probability distributions.
        for interest, available_time, explanation in product(
            self.INTERESTS,
            self.TIMES,
            self.EXPLANATIONS
        ):
            probabilities = self.calculate_cpt(
                interest, available_time, explanation
            )

            self.bn.cpt("Exhibit")[{
                "Interest": interest,
                "Time": available_time,
                "Explanation": explanation
            }] = probabilities

    def calculate_cpt(self, interest, available_time, explanation):
        """Generate normalized probabilities using domain assumptions."""

        weights = []

        for exhibit in self.INTERESTS:

            # Visitor interest is the dominant preference.
            weight = 6.0 if exhibit == interest else 1.0

            ideal_time, ideal_explanation = (
                self.EXHIBIT_PROFILES[exhibit]
            )

            if available_time == ideal_time:
                weight *= 1.5

            if explanation == ideal_explanation:
                weight *= 1.5

            weights.append(weight)

        total = sum(weights)

        return [weight / total for weight in weights]

    def infer(self, preferences):
        """Return posterior probabilities given visitor evidence."""

        engine = gum.LazyPropagation(self.bn)

        evidence = {
            "Interest": preferences["interest"],
            "Time": preferences["time"],
            "Explanation": preferences["explanation"]
        }

        engine.setEvidence(evidence)
        engine.makeInference()

        posterior = engine.posterior("Exhibit").tolist()

        return {
            exhibit: float(probability)
            for exhibit, probability in zip(
                self.INTERESTS, posterior
            )
        }

    def recommend(self, preferences):
        """Return the highest-probability exhibit and distribution."""

        probabilities = self.infer(preferences)

        recommendation = max(
            probabilities,
            key=probabilities.get
        )

        return recommendation, probabilities


def main():
    """Verify Network A using all possible evidence combinations."""

    model = RecommendationBN()

    print("=" * 60)
    print("EngageBot - Bayesian Network A")
    print("Personalized Exhibit Recommendation")
    print("=" * 60)

    print("\nNETWORK STRUCTURE")
    print(model.bn)

    print("\nCONDITIONAL PROBABILITY TABLE")
    print(model.bn.cpt("Exhibit"))

    print("\nTESTING ALL 12 VISITOR SCENARIOS")

    count = 0

    for interest, available_time, explanation in product(
        model.INTERESTS,
        model.TIMES,
        model.EXPLANATIONS
    ):
        preferences = {
            "interest": interest,
            "time": available_time,
            "explanation": explanation
        }

        recommendation, probabilities = model.recommend(
            preferences
        )

        assert isclose(
            sum(probabilities.values()),
            1.0,
            abs_tol=1e-8
        )

        assert all(
            0 <= probability <= 1
            for probability in probabilities.values()
        )

        assert recommendation == interest

        expected = model.calculate_cpt(
            interest, available_time, explanation
        )

        for exhibit, probability in zip(
            model.INTERESTS, expected
        ):
            assert isclose(
                probabilities[exhibit],
                probability,
                abs_tol=1e-8
            )

        count += 1

        print(
            f"\nScenario {count}: "
            f"{interest}, {available_time}, {explanation}"
        )

        for exhibit, probability in probabilities.items():
            print(f"  {exhibit:12s}: {probability:.2%}")

        print(f"  Recommendation: {recommendation}")
        print("  Result: PASS")

    # Verify that secondary preferences influence inference.
    base = {
        "interest": "Technology",
        "time": "Short",
        "explanation": "Brief"
    }

    changed_time = dict(base, time="Long")
    changed_explanation = dict(base, explanation="Detailed")

    assert model.infer(base) != model.infer(changed_time)
    assert model.infer(base) != model.infer(changed_explanation)

    print("\nALL 12 RECOMMENDATION TESTS PASSED")
    print("TIME INFLUENCE TEST PASSED")
    print("EXPLANATION INFLUENCE TEST PASSED")


if __name__ == "__main__":
    main()
