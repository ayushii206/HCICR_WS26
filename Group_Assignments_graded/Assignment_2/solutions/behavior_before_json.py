"""
HCICR Assignment 2 - BML-inspired behaviour dictionary.

Times are measured in seconds from the beginning
of the multimodal interaction.
"""

BEHAVIORS = {
    "id": "greeting_01",
    "character": "Pepper",
    "behaviors": [
        {
            "id": "gaze1",
            "type": "gaze",
            "target": "human",
            "start": 0.0,
            "end": 4.0
        },
        {
            "id": "wave1",
            "type": "gesture",
            "lexeme": "WAVE",
            "hand": "RIGHT",
            "start": 1.0,
            "end": 3.5
        },
        {
            "id": "speech1",
            "type": "speech",
            "text": "Hello!",
            "start": 1.0,
            "end": 1.888
        },
        {
            "id": "speech2",
            "type": "speech",
            "text": "Glad to see you!!",
            "start": 3.5,
            "end": 4.94
        },
        {
            "id": "nod1",
            "type": "head",
            "lexeme": "NOD",
            "start": 3.5,
            "end": 4.94
        },
        {
            "id": "swirl1",
            "type": "posture",
            "stance": "HAPPY_SWIRL",
            "start": 5.5,
            "end": 11.5
        }
    ]
}
