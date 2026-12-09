"""Exhibit knowledge base. Each segment is spoken as one utterance."""

EXHIBITS = {
    "technology": {
        "name": "the Zuse Z3 computer",
        "brief": [
            "The Z3, finished by Konrad Zuse in Berlin in 1941, was the first working programmable computer.",
            "It calculated with about two thousand six hundred telephone relays instead of electronic chips.",
        ],
        "detailed": [
            "The Z3, finished by Konrad Zuse in Berlin in 1941, was the first working programmable computer.",
            "It calculated with about two thousand six hundred telephone relays, and you could hear it clicking as it worked.",
            "Programs were punched into discarded film strips, and numbers were stored in binary, as in your phone today.",
            "The original was destroyed in a wartime air raid. Zuse later built a replica, now shown in Munich.",
        ],
        "question": "Quick question: do you think your phone still counts in zeros and ones?",
    },
    "art": {
        "name": "The Starry Night",
        "brief": [
            "Vincent van Gogh painted The Starry Night in June 1889, while staying at an asylum in southern France.",
            "The swirling sky was inspired by the view from his window, painted partly from memory.",
        ],
        "detailed": [
            "Vincent van Gogh painted The Starry Night in June 1889, while staying at an asylum in southern France.",
            "He saw the view from an east facing window, but the little village was added from his imagination.",
            "Look at the thick brush strokes. They make the sky appear to move around the stars.",
            "The painting has been in the Museum of Modern Art in New York since 1941.",
        ],
        "question": "Quick question: does the sky look calm or restless to you?",
    },
    "history": {
        "name": "the Rosetta Stone",
        "brief": [
            "The Rosetta Stone carries one decree from the year 196 before the common era, written in three scripts.",
            "Because scholars could read the Greek text, it became the key to Egyptian hieroglyphs.",
        ],
        "detailed": [
            "The Rosetta Stone carries one decree from the year 196 before the common era, written in three scripts.",
            "Soldiers of Napoleon's army found it in 1799 near the Egyptian town of Rashid, also called Rosetta.",
            "Because scholars could read the Greek text, they had a way into the Egyptian scripts.",
            "In 1822, Jean Francois Champollion announced the breakthrough in reading hieroglyphs.",
        ],
        "question": "Quick question: which of the three scripts would you try to read first?",
    },
}
