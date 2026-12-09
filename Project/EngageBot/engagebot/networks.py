"""The two Bayesian networks of the EngageBot proposal (pyAgrum).

Network A: Interest, AvailableTime, DetailPreference -> RecommendedExhibit
Network B: Gaze, Response, Duration -> Engagement -> AdaptiveBehavior

All probabilities are design assumptions, to be revised after testing.
Evidence that was never observed is simply left out and marginalised.
"""
from itertools import product

import pyAgrum as gum

EXHIBITS = ["technology", "art", "history"]
TIMES = ["short", "long"]
DETAILS = ["brief", "detailed"]
GAZE = ["toward", "away"]
RESPONSE = ["responsive", "unresponsive"]
DURATION = ["short", "long"]
ENGAGEMENT = ["high", "medium", "low"]
BEHAVIORS = ["continue", "ask_question", "shorten"]

# Network A assumptions: how strongly stated interest dominates, and how time
# and detail preference shift suitability (this decides the alternative offer).
INTEREST_MATCH = 6.0
TIME_FIT = {
    "short": {"technology": 0.8, "art": 1.5, "history": 1.0},
    "long": {"technology": 1.3, "art": 1.0, "history": 1.2},
}
DETAIL_FIT = {
    "brief": {"technology": 1.0, "art": 1.3, "history": 0.8},
    "detailed": {"technology": 1.2, "art": 1.0, "history": 1.4},
}


def _variable(name, labels):
    var = gum.LabelizedVariable(name, name, 0)
    for label in labels:
        var.addLabel(label)
    return var


def _build(nodes, arcs):
    bn = gum.BayesNet()
    for name, labels in nodes:
        bn.add(_variable(name, labels))
    for parent, child in arcs:
        bn.addArc(parent, child)
    return bn


def _posterior(bn, target, evidence):
    ie = gum.LazyPropagation(bn)
    ie.setEvidence(evidence)
    ie.makeInference()
    labels = bn.variable(target).labels()
    return dict(zip(labels, ie.posterior(target).tolist()))


class ExhibitRecommender:
    """Network A."""

    def __init__(self):
        self.bn = _build(
            [("Interest", EXHIBITS), ("Time", TIMES), ("Detail", DETAILS),
             ("Exhibit", EXHIBITS)],
            [("Interest", "Exhibit"), ("Time", "Exhibit"), ("Detail", "Exhibit")],
        )
        self.bn.cpt("Interest").fillWith([1 / 3] * 3)
        self.bn.cpt("Time").fillWith([0.5, 0.5])
        self.bn.cpt("Detail").fillWith([0.5, 0.5])
        for interest, time, detail in product(EXHIBITS, TIMES, DETAILS):
            weights = [
                (INTEREST_MATCH if e == interest else 1.0)
                * TIME_FIT[time][e] * DETAIL_FIT[detail][e]
                for e in EXHIBITS
            ]
            total = sum(weights)
            self.bn.cpt("Exhibit")[{"Interest": interest, "Time": time, "Detail": detail}] = [
                w / total for w in weights
            ]

    def recommend(self, interest=None, time=None, detail=None):
        """Posterior over exhibits. Unknown preferences are passed as None."""
        evidence = {"Interest": interest, "Time": time, "Detail": detail}
        return _posterior(self.bn, "Exhibit", {k: v for k, v in evidence.items() if v})


class EngagementModel:
    """Network B."""

    # P(Engagement | Gaze, Response, Duration) as [high, medium, low]
    ENGAGEMENT_CPT = {
        ("toward", "responsive", "short"): [0.85, 0.12, 0.03],
        ("toward", "responsive", "long"): [0.70, 0.22, 0.08],
        ("toward", "unresponsive", "short"): [0.25, 0.55, 0.20],
        ("toward", "unresponsive", "long"): [0.15, 0.50, 0.35],
        ("away", "responsive", "short"): [0.20, 0.60, 0.20],
        ("away", "responsive", "long"): [0.10, 0.55, 0.35],
        ("away", "unresponsive", "short"): [0.04, 0.21, 0.75],
        ("away", "unresponsive", "long"): [0.02, 0.10, 0.88],
    }
    # P(AdaptiveBehavior | Engagement) as [continue, ask_question, shorten]
    BEHAVIOR_CPT = {
        "high": [0.90, 0.08, 0.02],
        "medium": [0.20, 0.65, 0.15],
        "low": [0.05, 0.20, 0.75],
    }

    def __init__(self):
        self.bn = _build(
            [("Gaze", GAZE), ("Response", RESPONSE), ("Duration", DURATION),
             ("Engagement", ENGAGEMENT), ("Behavior", BEHAVIORS)],
            [("Gaze", "Engagement"), ("Response", "Engagement"),
             ("Duration", "Engagement"), ("Engagement", "Behavior")],
        )
        self.bn.cpt("Gaze").fillWith([0.7, 0.3])
        self.bn.cpt("Response").fillWith([0.7, 0.3])
        self.bn.cpt("Duration").fillWith([0.6, 0.4])
        for (gaze, response, duration), dist in self.ENGAGEMENT_CPT.items():
            self.bn.cpt("Engagement")[
                {"Gaze": gaze, "Response": response, "Duration": duration}] = dist
        for level, dist in self.BEHAVIOR_CPT.items():
            self.bn.cpt("Behavior")[{"Engagement": level}] = dist

    def assess(self, gaze_toward=None, response=None, duration=None):
        """Return (P(engagement), P(behavior), chosen behavior).

        gaze_toward is the fraction of recent frames looking at the robot and
        enters the network as soft evidence.
        """
        evidence = {}
        if gaze_toward is not None:
            # keep soft evidence away from 0/1: the detector is never certain
            p = min(max(gaze_toward, 0.05), 0.95)
            likelihood = [p / 0.7, (1 - p) / 0.3]  # posterior / prior of Gaze
            evidence["Gaze"] = [v / max(likelihood) for v in likelihood]
        if response:
            evidence["Response"] = response
        if duration:
            evidence["Duration"] = duration
        engagement = _posterior(self.bn, "Engagement", evidence)
        behavior = _posterior(self.bn, "Behavior", evidence)
        return engagement, behavior, max(behavior, key=behavior.get)
