"""Input processing for visitor utterances: validation, abuse filter, parsing."""
import re

MAX_LENGTH = 200

# Whole-word matching, so "classic" or "assistant" never trigger the filter.
ABUSIVE = {
    "stupid", "idiot", "idiotic", "dumb", "moron", "shut up", "useless",
    "crap", "damn", "hell", "bastard", "bitch", "asshole", "fuck", "fucking",
    "shit", "bullshit",
}

QUIT_WORDS = {"bye", "goodbye", "stop", "quit", "exit", "leave"}


def normalise(text):
    text = (text or "").strip().lower()[:MAX_LENGTH]
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9' ]", " ", text)).strip()


def _has(text, words):
    return any(re.search(rf"\b{re.escape(w)}\b", text) for w in words)


def is_abusive(text):
    return _has(normalise(text), ABUSIVE)


def wants_to_leave(text):
    text = normalise(text)
    return _has(text, QUIT_WORDS) and len(text.split()) <= 5


def parse_choice(text, options):
    """options: {label: [keywords]}. Returns a label only if exactly one matches."""
    text = normalise(text)
    found = [label for label, words in options.items() if _has(text, words)]
    return found[0] if len(found) == 1 else None


def parse_interest(text):
    return parse_choice(text, {
        "technology": ["technology", "tech", "computer", "computers", "science", "robots", "machines"],
        "art": ["art", "arts", "painting", "paintings"],
        "history": ["history", "historical", "ancient", "egypt", "archaeology"],
    })


def parse_detail(text):
    return parse_choice(text, {
        "brief": ["brief", "short", "quick", "summary"],
        "detailed": ["detailed", "detail", "details", "long", "full", "in depth"],
    })


def parse_time(text, short_limit_minutes=15):
    text = normalise(text)
    if _has(text, ["not much", "not a lot", "not long", "not very long"]):
        return "short"
    if _has(text, ["half an hour", "half hour"]):
        return "long"
    amount = re.search(r"\b(\d+)\s*(minutes?|mins?|hours?|hrs?)?\b", text)
    if amount:
        minutes = int(amount.group(1)) * (60 if (amount.group(2) or "").startswith("h") else 1)
        return "short" if minutes <= short_limit_minutes else "long"
    return parse_choice(text, {
        "short": ["short", "little", "not much", "hurry", "few minutes", "five minutes",
                  "ten minutes", "fifteen minutes"],
        "long": ["long", "lot", "plenty", "all day", "hour", "hours", "twenty minutes",
                 "thirty minutes", "enough time"],
    })


def parse_yes_no(text):
    return parse_choice(text, {
        "yes": ["yes", "yeah", "yep", "sure", "okay", "ok", "please"],
        "no": ["no", "nope", "not"],
    })
