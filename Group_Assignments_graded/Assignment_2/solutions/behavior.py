"""
HCICR Assignment 2 - BML behaviour specification loader.

Loads the multimodal behaviour specification from a JSON file
and validates the scheduling information.
"""

import json
from pathlib import Path


def load_bml(filename="greeting_bml.json"):
    """Load and validate a BML-inspired JSON behaviour dictionary."""
    path = Path(__file__).resolve().parent / filename

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("The BML specification must be a dictionary.")

    behaviors = data.get("behaviors")

    if not isinstance(behaviors, list):
        raise ValueError("BML must contain a behaviours list.")

    identifiers = set()

    for behavior in behaviors:
        required = ("id", "type", "start", "end")

        for key in required:
            if key not in behavior:
                raise ValueError(f"Missing behaviour property: {key}")

        identifier = behavior["id"]

        if identifier in identifiers:
            raise ValueError(f"Duplicate behaviour ID: {identifier}")

        identifiers.add(identifier)

        start = behavior["start"]
        end = behavior["end"]

        if (not isinstance(start, (int, float))
                or not isinstance(end, (int, float))
                or isinstance(start, bool)
                or isinstance(end, bool)
                or start < 0 or end <= start):
            raise ValueError(
                f"Invalid timing for behaviour {identifier}"
            )

    return data


BEHAVIORS = load_bml()
