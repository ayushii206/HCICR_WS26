"""State based interaction controller.

The conversation is written as a generator that yields Say / Listen actions.
tick() advances it once per frame and layers the interrupts on top: face loss,
abusive language and the visitor wanting to leave.
"""
from . import language
from .content import EXHIBITS
from .networks import EngagementModel, ExhibitRecommender

GREETING = "Hello, and welcome to the museum! I am EngageBot, your guide."
WAITING = "I will wait here until you are back."
WELCOME_BACK = "Welcome back."
WARNING = "I am happy to help, but let us keep our conversation respectful."
GOODBYE = "Thank you for visiting. Enjoy the rest of the museum. Goodbye!"
END_ABUSE = "I will end our conversation here. Our staff can help you at the front desk. Goodbye."

LONG_INTERACTION_S = 45.0
LISTEN_TIMEOUT_S = 8.0


class Say:
    def __init__(self, text, gesture="explain"):
        self.text, self.gesture, self.started = text, gesture, False


class Listen:
    def __init__(self, timeout=LISTEN_TIMEOUT_S):
        self.timeout, self.deadline = timeout, None


class PresenceFilter:
    """Debounces raw face detections so that short dropouts are ignored."""

    def __init__(self, confirm=0.6, grace=2.5, abandon=12.0):
        self.confirm, self.grace, self.abandon = confirm, grace, abandon
        self.status = "absent"
        self._seen_since = None
        self._last_seen = None

    def update(self, now, detected):
        if detected:
            self._last_seen = now
            if self._seen_since is None:
                self._seen_since = now
            if self.status == "lost" or now - self._seen_since >= self.confirm:
                self.status = "present"
        else:
            self._seen_since = None
            if self.status != "absent":
                missing = now - self._last_seen
                if missing >= self.abandon:
                    self.status = "absent"
                elif missing >= self.grace:
                    self.status = "lost"
        return self.status


class InteractionController:
    def __init__(self, recommender=None, engagement=None):
        self.recommender = recommender or ExhibitRecommender()
        self.engagement_model = engagement or EngagementModel()
        self.presence = PresenceFilter()
        self.log = []  # (speaker, text)
        self.reset()

    def reset(self):
        self.state = "IDLE"
        self.flow = self.action = None
        self.paused = False
        self.strikes = 0
        self.pending_input = None
        self.last_question = ""
        self.preferences = {}
        self.exhibit = None
        self.exhibit_probs = {}
        self.engagement_probs = {}
        self.behavior_probs = {}
        self.behavior = None
        self.evidence = {}
        self._gaze = []
        self._now = 0.0

    # ------------------------------------------------------------ main loop
    def tick(self, now, percept, heard=None, busy=False):
        """Advance one frame. Returns commands: ("say", text, gesture) / ("stop",)."""
        self._now = now
        out = []
        status = self.presence.update(now, percept.present)

        if self.state == "IDLE":
            if status == "present":
                self._start(self._conversation())
            return out
        if self.state == "DONE":
            if status == "absent":
                self.reset()
            return out

        if heard:
            self.log.append(("Visitor", heard))
            if self._interrupt(heard, out):
                return out

        if status == "absent":
            self.log.append(("System", "visitor left, session reset"))
            self.reset()
            return [("stop",)]
        if status == "lost" and not self.paused:
            self.paused = True
            out.append(("stop",))
            self._speak(out, WAITING, "wait")
            return out
        if self.paused:
            if status == "present":
                self._resume(out)
            return out

        if heard:
            self.pending_input = heard
        if self.state == "EXPLAIN" and isinstance(self.action, Say) and busy:
            self._gaze.append(percept.present and percept.gaze_toward)
        self._advance(now, out, busy)
        return out

    def _start(self, flow):
        self.flow = flow
        self.action = next(flow)  # also moves the state away from IDLE

    def _advance(self, now, out, busy):
        action = self.action
        if busy:
            return
        if isinstance(action, Say):
            if not action.started:
                action.started = True
                self._speak(out, action.text, action.gesture)
                return
            self._send(None)
        elif isinstance(action, Listen):
            if action.deadline is None:
                action.deadline = now + action.timeout
            if self.pending_input:
                reply, self.pending_input = self.pending_input, None
                self._send(reply)
            elif now >= action.deadline:
                self.log.append(("System", "no reply"))
                self._send(None)

    def _send(self, value):
        try:
            self.action = self.flow.send(value)
        except StopIteration:
            self.action, self.state = None, "DONE"

    def _speak(self, out, text, gesture):
        self.log.append(("Robot", text))
        out.append(("say", text, gesture))

    # ----------------------------------------------------------- interrupts
    def _interrupt(self, heard, out):
        if self.state == "FAREWELL":
            return True
        if language.is_abusive(heard):
            self.strikes += 1
            out.append(("stop",))
            if self.strikes >= 2:
                self.paused = False
                self._start(self._farewell(END_ABUSE))
            else:
                self._speak(out, WARNING, "calm")
                self._repeat_current()
            return True
        if language.wants_to_leave(heard):
            out.append(("stop",))
            self.paused = False
            self._start(self._farewell(GOODBYE))
            return True
        return False

    def _repeat_current(self):
        """Make the interrupted step run again once the robot is free."""
        if isinstance(self.action, Say):
            self.action.started = False
        elif isinstance(self.action, Listen):
            # re-ask first, then listen again
            listen = Listen(self.action.timeout)
            question, flow = self.last_question, self.flow

            def replay():
                yield Say(question, "ask")
                reply = yield listen
                try:
                    step = flow.send(reply)
                    while True:
                        step = flow.send((yield step))
                except StopIteration:
                    return

            self._start(replay())

    def _resume(self, out):
        self.paused = False
        self._gaze = []  # frames from before the interruption say nothing about now
        self._speak(out, WELCOME_BACK, "welcome")
        self._repeat_current()

    # --------------------------------------------------------- conversation
    def _ask(self, question, gesture="ask"):
        self.last_question = question
        self.pending_input = None
        yield Say(question, gesture)
        reply = yield Listen()
        return reply

    def _ask_choice(self, question, parser, retry):
        for attempt in range(3):
            reply = yield from self._ask(question if attempt == 0 else retry)
            value = parser(reply) if reply else None
            if value:
                return value
        yield Say("No problem, we can continue without that.", "calm")
        return None

    def _conversation(self):
        self.state = "GREET"
        yield Say(GREETING, "wave")

        self.state = "ASK_INTEREST"
        interest = yield from self._ask_choice(
            "Are you interested in technology, art, or history?", language.parse_interest,
            "Sorry, I did not catch that. Please say technology, art, or history.")
        self._update_recommendation(interest=interest)

        self.state = "ASK_DETAIL"
        detail = yield from self._ask_choice(
            "Would you prefer a brief or a detailed explanation?", language.parse_detail,
            "Please say brief, or detailed.")
        self._update_recommendation(detail=detail)

        self.state = "ASK_TIME"
        time = yield from self._ask_choice(
            "How much time do you have?", language.parse_time,
            "Roughly how many minutes do you have?")
        self._update_recommendation(time=time)

        ranked = sorted(self.exhibit_probs, key=self.exhibit_probs.get, reverse=True)
        self.exhibit, alternative = ranked[0], ranked[1]
        version = "detailed" if detail == "detailed" and time != "short" else "brief"

        self.state = "RECOMMEND"
        yield Say(f"I recommend {EXHIBITS[self.exhibit]['name']}. I estimate a "
                  f"{round(100 * self.exhibit_probs[self.exhibit])} percent match with your preferences.",
                  "present")
        if detail == "detailed" and version == "brief":
            yield Say("Since your time is short, I will keep it brief.", "calm")

        yield from self._explain(self.exhibit, version, alternative)
        yield from self._farewell(GOODBYE)

    def _update_recommendation(self, **new):
        self.preferences.update({k: v for k, v in new.items() if v})
        self.exhibit_probs = self.recommender.recommend(**self.preferences)

    def _explain(self, exhibit, version, alternative):
        segments = list(EXHIBITS[exhibit][version])
        response, asked, started = None, False, self._now
        self.engagement_probs, self.behavior_probs, self.evidence = {}, {}, {}
        index = 0
        while index < len(segments):
            self.state = "EXPLAIN"
            self._gaze = []
            yield Say(segments[index], "explain")
            index += 1
            if index == len(segments):
                return

            behavior = self._assess(response, self._now - started)
            if behavior == "continue":
                continue
            if behavior == "ask_question":
                self.state = "ENGAGE"
                question = "Shall I carry on?" if asked else EXHIBITS[exhibit]["question"]
                reply = yield from self._ask(question)
                asked = True
                response = "responsive" if reply else "unresponsive"
                if reply:
                    yield Say("Thank you for telling me.", "nod")
                else:
                    self._assess(response, self._now - started)
                    if self.behavior != "shorten":
                        continue
                    behavior = "shorten"
            if behavior == "shorten":
                self.state = "OFFER"
                reply = yield from self._ask(
                    f"I will keep this short. Would you rather see {EXHIBITS[alternative]['name']} instead?",
                    "offer")
                if reply and language.parse_yes_no(reply) == "yes":
                    self.exhibit = alternative
                    yield from self._explain(alternative, "brief", exhibit)
                else:
                    self.state = "WRAP_UP"
                    yield Say("Then just one last point. " + segments[-1], "explain")
                return

    def _assess(self, response, elapsed):
        gaze = sum(self._gaze) / len(self._gaze) if self._gaze else None
        duration = "long" if elapsed > LONG_INTERACTION_S else "short"
        self.engagement_probs, self.behavior_probs, self.behavior = \
            self.engagement_model.assess(gaze, response, duration)
        self.evidence = {
            "gaze toward": "unknown" if gaze is None else f"{round(100 * gaze)}%",
            "response": response or "not asked",
            "duration": duration,
        }
        return self.behavior

    def _farewell(self, text):
        self.state = "FAREWELL"
        yield Say(text, "farewell")
