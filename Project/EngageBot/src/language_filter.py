"""EngageBot: Basic abusive language filtering."""

import re


class LanguageFilter:
    """Identify common abusive words and phrases."""

    BLOCKED_WORDS = {
        "fuck", "fucking", "shit", "bitch",
        "idiot", "stupid", "asshole", "bastard",
        "moron", "dumbass"
    }

    BLOCKED_PHRASES = {
        "shut up",
        "go to hell"
    }

    @classmethod
    def is_abusive(cls, text):
        """Check normalized text for blocked language."""

        words = re.findall(r"[a-z]+", text.lower())
        normalized = " ".join(words)

        if set(words) & cls.BLOCKED_WORDS:
            return True

        return any(
            f" {phrase} " in f" {normalized} "
            for phrase in cls.BLOCKED_PHRASES
        )

    @staticmethod
    def polite_response():
        """Return a socially appropriate response."""

        return (
            "I am happy to assist you, but please "
            "keep our conversation respectful."
        )
