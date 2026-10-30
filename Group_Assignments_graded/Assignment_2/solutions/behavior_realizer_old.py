"""
HCICR Assignment 2 - Task 2
Multimodal behaviour realization for Pepper in qiBullet.

Extends the waving and speaking functionality from Assignment 1.
"""

import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

from behavior import BEHAVIORS


class BehaviorRealizer:
    """Execute and synchronize BML-described robot behaviours."""

    def __init__(self, pepper):
        """Initialize the realizer with a qiBullet Pepper robot."""
        self.pepper = pepper

    def gaze(self, behavior):
        """Raise Pepper's head to simulate looking at a human."""
        self.pepper.setAngles("HeadPitch", -0.25, 0.3)
        time.sleep(behavior["end"] - behavior["start"])

        # Return the head toward neutral.
        self.pepper.setAngles("HeadPitch", 0.0, 0.3)

    def wave(self, behavior):
        """Wave Pepper's right arm without resetting the whole robot."""
        duration = behavior["end"] - behavior["start"]

        # Raise the right arm, based on Assignment 1.
        self.pepper.setAngles("RShoulderPitch", -0.5, 0.5)
        self.pepper.setAngles("RShoulderRoll", -0.3, 0.5)
        self.pepper.setAngles("RElbowRoll", 1.0, 0.5)

        time.sleep(0.7)

        # Perform two waving cycles.
        remaining = max(0.0, duration - 0.7)

        for _ in range(2):
            self.pepper.setAngles("RElbowRoll", 0.4, 0.5)
            time.sleep(remaining / 4)

            self.pepper.setAngles("RElbowRoll", 1.0, 0.5)
            time.sleep(remaining / 4)

        # Return only the right arm to a resting position.
        self.pepper.setAngles("RShoulderPitch", 1.5, 0.5)
        self.pepper.setAngles("RShoulderRoll", -0.1, 0.5)
        self.pepper.setAngles("RElbowRoll", 0.8, 0.5)

    def speak(self, behavior):
        """Play the pre-generated speech audio from Assignment 1."""
        audio_files = {
            "speech1": "hello.mp3",
            "speech2": "glad_to_see_you.mp3"
        }

        filename = audio_files[behavior["id"]]
        print(f"Pepper says: {behavior['text']}", flush=True)
        subprocess.run(["afplay", filename], check=True)

    def nod(self, behavior):
        """Move Pepper's head up and down to simulate nodding."""
        duration = behavior["end"] - behavior["start"]

        for _ in range(2):
            self.pepper.setAngles("HeadPitch", 0.25, 0.4)
            time.sleep(duration / 4)

            self.pepper.setAngles("HeadPitch", -0.15, 0.4)
            time.sleep(duration / 4)

        self.pepper.setAngles("HeadPitch", 0.0, 0.4)

    def swirl(self, behavior):
        """Perform a happy body rotation with raised arms."""
        duration = behavior["end"] - behavior["start"]

        # Raise both arms for an expressive posture.
        self.pepper.setAngles("LShoulderPitch", -0.3, 0.5)
        self.pepper.setAngles("RShoulderPitch", -0.3, 0.5)
        time.sleep(0.5)

        # Rotate around Pepper's vertical axis.
        self.pepper.moveTo(0.0, 0.0, 6.28, 1.0, 1.0)
        time.sleep(max(0.0, duration - 0.5))

    def execute(self, behavior, start_time):
        """Execute one behaviour at its specified BML start time."""
        scheduled_start = start_time + behavior["start"]
        delay = scheduled_start - time.monotonic()

        if delay > 0:
            time.sleep(delay)

        behavior_type = behavior["type"]
        print(f"Starting {behavior['id']}", flush=True)

        if behavior_type == "gaze":
            self.gaze(behavior)
        elif behavior_type == "gesture":
            self.wave(behavior)
        elif behavior_type == "speech":
            self.speak(behavior)
        elif behavior_type == "head":
            self.nod(behavior)
        elif behavior_type == "posture":
            self.swirl(behavior)
        else:
            raise ValueError(f"Unknown behaviour: {behavior_type}")

        print(f"Finished {behavior['id']}", flush=True)

    def run(self):
        """Schedule all behaviours concurrently using a thread pool."""
        start_time = time.monotonic()

        with ThreadPoolExecutor(max_workers=6) as executor:
            futures = [
                executor.submit(self.execute, b, start_time)
                for b in BEHAVIORS["behaviors"]
            ]

            # Propagate exceptions from behaviour threads.
            for future in futures:
                future.result()
