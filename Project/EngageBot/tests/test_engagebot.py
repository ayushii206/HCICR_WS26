"""Tests for the decision making: networks, language input and the controller."""
import itertools

import pytest

from engagebot import language
from engagebot.behavior import GESTURES, REST, gesture_pose
from engagebot.controller import END_ABUSE, WAITING, WARNING, InteractionController
from engagebot.networks import EXHIBITS, EngagementModel, ExhibitRecommender
from engagebot.perception import Percept


# ------------------------------------------------------------------ networks
def test_recommendation_follows_stated_interest():
    recommender = ExhibitRecommender()
    for interest, time, detail in itertools.product(EXHIBITS, ["short", "long"], ["brief", "detailed"]):
        probabilities = recommender.recommend(interest, time, detail)
        assert sum(probabilities.values()) == pytest.approx(1.0)
        assert max(probabilities, key=probabilities.get) == interest


def test_time_changes_the_alternative():
    recommender = ExhibitRecommender()
    short = recommender.recommend("technology", "short", "brief")
    long = recommender.recommend("technology", "long", "detailed")
    assert short["art"] > short["history"]
    assert long["history"] > long["art"]


def test_unknown_preferences_are_marginalised():
    probabilities = ExhibitRecommender().recommend()
    assert sum(probabilities.values()) == pytest.approx(1.0)


@pytest.mark.parametrize("gaze, response, duration, expected", [
    (1.0, None, "short", "continue"),
    (1.0, "responsive", "long", "continue"),
    (1.0, "unresponsive", "short", "ask_question"),
    (0.0, None, "short", "ask_question"),
    (0.0, "responsive", "short", "ask_question"),
    (0.0, None, "long", "shorten"),
    (0.0, "unresponsive", "short", "shorten"),
])
def test_adaptive_behaviour(gaze, response, duration, expected):
    engagement, behaviour, chosen = EngagementModel().assess(gaze, response, duration)
    assert sum(engagement.values()) == pytest.approx(1.0)
    assert sum(behaviour.values()) == pytest.approx(1.0)
    assert chosen == expected


# ------------------------------------------------------------------ language
@pytest.mark.parametrize("text", ["you stupid robot", "SHUT UP!", "what the hell"])
def test_abusive_language_is_caught(text):
    assert language.is_abusive(text)


@pytest.mark.parametrize("text", ["a classic painting", "hello there", "the shell exhibit"])
def test_harmless_words_pass(text):
    assert not language.is_abusive(text)


def test_parsing():
    assert language.parse_interest("I love paintings") == "art"
    assert language.parse_interest("art or history") is None
    assert language.parse_detail("a detailed one please") == "detailed"
    assert language.parse_time("5 minutes") == "short"
    assert language.parse_time("about thirty minutes") == "long"
    assert language.parse_time("half an hour") == "long"
    assert language.parse_time("1 hour") == "long"
    assert language.parse_time("not a lot") == "short"
    assert language.parse_yes_no("no thanks") == "no"


# ----------------------------------------------------------------- behaviour
def test_gestures_start_from_rest_and_stay_complete():
    for name in GESTURES:
        for t in (0.0, 0.5, 2.0, 30.0):
            assert set(gesture_pose(name, t)) == set(REST)
        assert gesture_pose(name, 0.0) == pytest.approx(REST)


# ---------------------------------------------------------------- controller
class Sim:
    """Drives the controller on a virtual clock; each utterance takes 1 s."""

    DT = 0.1

    def __init__(self):
        self.controller = InteractionController()
        self.now, self.busy_until, self.said = 0.0, 0.0, []

    def tick(self, present=True, toward=True, heard=None):
        self.now += self.DT
        commands = self.controller.tick(self.now, Percept(present, present and toward),
                                        heard, self.now < self.busy_until)
        for command in commands:
            if command[0] == "say":
                self.said.append(command[1])
                self.busy_until = self.now + 1.0
            else:
                self.busy_until = self.now

    def run(self, seconds, **percept):
        for _ in range(int(seconds / self.DT)):
            self.tick(**percept)

    def until(self, state, limit=60, **percept):
        from engagebot.controller import Listen
        for _ in range(int(limit / self.DT)):
            self.tick(**percept)
            listening = isinstance(self.controller.action, Listen)
            if self.controller.state == state and (listening or state in ("DONE", "EXPLAIN")):
                return
        raise AssertionError(f"never reached {state}, stuck in {self.controller.state}")

    def answer(self, state, text):
        self.until(state)
        self.tick(heard=text)

    def preferences(self):
        self.answer("ASK_INTEREST", "history")
        self.answer("ASK_DETAIL", "detailed")
        self.answer("ASK_TIME", "an hour")


def test_attentive_visitor_hears_everything():
    sim = Sim()
    sim.preferences()
    sim.until("DONE")
    assert sim.controller.exhibit == "history"
    assert any("Champollion" in line for line in sim.said)
    assert "Goodbye" in sim.said[-1]


def test_inattentive_visitor_is_offered_an_alternative():
    sim = Sim()
    sim.preferences()
    sim.until("EXPLAIN")
    sim.until("ENGAGE", toward=False)
    sim.until("OFFER", toward=False)  # silence after the question
    sim.tick(heard="yes please")
    sim.until("DONE")
    assert sim.controller.exhibit != "history"


def test_declined_alternative_wraps_up():
    sim = Sim()
    sim.preferences()
    sim.until("EXPLAIN")
    sim.until("OFFER", toward=False)
    sim.tick(heard="no thanks")
    sim.until("DONE")
    assert any(line.startswith("Then just one last point.") for line in sim.said)


def test_short_face_loss_is_ignored():
    sim = Sim()
    sim.until("ASK_INTEREST")
    sim.run(1.5, present=False)
    assert not sim.controller.paused and WAITING not in sim.said


def test_long_face_loss_pauses_and_repeats_the_question():
    sim = Sim()
    sim.until("ASK_INTEREST")
    question = sim.said[-1]
    sim.run(4.0, present=False)
    assert sim.controller.paused and sim.said[-1] == WAITING
    sim.run(3.0)
    assert not sim.controller.paused
    assert sim.said[-2:] == ["Welcome back.", question]
    sim.answer("ASK_INTEREST", "art")
    sim.until("ASK_DETAIL")
    assert sim.controller.preferences == {"interest": "art"}


def test_visitor_leaving_resets_the_session():
    sim = Sim()
    sim.until("ASK_INTEREST")
    sim.run(15.0, present=False)
    assert sim.controller.state == "IDLE" and not sim.controller.preferences


def test_abuse_warns_once_then_ends():
    sim = Sim()
    sim.answer("ASK_INTEREST", "you idiot")
    assert sim.said[-1] == WARNING
    sim.answer("ASK_INTEREST", "stupid machine")
    sim.until("DONE")
    assert sim.said[-1] == END_ABUSE


def test_visitor_can_leave_at_any_time():
    sim = Sim()
    sim.answer("ASK_INTEREST", "bye")
    sim.until("DONE")
    assert "Goodbye" in sim.said[-1]


def test_silent_visitor_still_gets_a_recommendation():
    sim = Sim()
    sim.until("DONE", limit=200)
    assert sim.controller.preferences == {} and sim.controller.exhibit in EXHIBITS
