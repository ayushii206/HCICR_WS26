"""Validate timing relationships in the greeting BML specification."""

from behavior import BEHAVIORS

behaviors = {
    b["id"]: b for b in BEHAVIORS["behaviors"]
}

gaze = behaviors["gaze1"]
wave = behaviors["wave1"]
hello = behaviors["speech1"]
greeting = behaviors["speech2"]
nod = behaviors["nod1"]
swirl = behaviors["swirl1"]

# Gaze begins before the greeting.
assert gaze["start"] < wave["start"]

# Wave and Hello begin simultaneously.
assert wave["start"] == hello["start"]

# Second sentence begins when waving finishes.
assert greeting["start"] == wave["end"]

# Nodding overlaps with the second sentence.
assert greeting["start"] <= nod["start"] < greeting["end"]

# Gaze continues briefly into the second sentence.
assert greeting["start"] < gaze["end"] < greeting["end"]

# Swirl starts after the greeting and nodding finish.
assert swirl["start"] >= max(greeting["end"], nod["end"])

print("All BML synchronization tests passed!")
