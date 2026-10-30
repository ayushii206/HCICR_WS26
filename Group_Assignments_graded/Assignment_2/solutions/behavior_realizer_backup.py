"""
HCICR Assignment 2 - Pepper multimodal behaviour realizer.

Reads BML-inspired behaviour specifications from behavior.py.
Schedules robot movements on the main thread for macOS compatibility.
Extends the waving and speaking ideas from Assignment 1.
"""

import subprocess
import time

from behavior import BEHAVIORS


class BehaviorRealizer:
    """Realize coordinated speech and nonverbal robot behaviours."""

    AUDIO_FILES = {
        "speech1": "hello.mp3",
        "speech2": "glad_to_see_you.mp3"
    }

    def __init__(self, pepper):
        """Store the Pepper robot and initialize audio tracking."""
        self.pepper = pepper
        self.audio_processes = []

    def get_behavior(self, behavior_id):
        """Find a behaviour in the BML-inspired dictionary."""
        return next(
            b for b in BEHAVIORS["behaviors"]
            if b["id"] == behavior_id
        )

    def build_schedule(self):
        """Build timed movement events from the BML dictionary."""
        events = []

        def add(when, name, action):
            events.append((when, name, action))

        gaze = self.get_behavior("gaze1")
        wave = self.get_behavior("wave1")
        hello = self.get_behavior("speech1")
        greeting = self.get_behavior("speech2")
        nod = self.get_behavior("nod1")
        swirl = self.get_behavior("swirl1")

        # Gaze begins before the greeting.
        add(gaze["start"], "Start gaze", lambda:
            self.pepper.setAngles("HeadPitch", -0.25, 0.3))

        # Right arm rises when the wave begins.
        add(wave["start"], "Start waving", self.raise_arm)

        wave_duration = wave["end"] - wave["start"]
        for i in range(4):
            t = wave["start"] + 0.5 + i * (wave_duration - 0.6) / 4
            angle = 0.4 if i % 2 == 0 else 1.0
            add(t, f"Wave movement {i+1}", lambda a=angle:
                self.pepper.setAngles("RElbowRoll", a, 0.6))

        add(wave["end"], "Lower arm", self.lower_arm)

        # Both speech segments follow their BML start times.
        add(hello["start"], "Say Hello", lambda:
            self.play_speech("speech1"))

        add(greeting["start"], "Say Glad to see you", lambda:
            self.play_speech("speech2"))

        # The head nod begins with the second sentence.
        # This takes over head control from gaze.
        nod_duration = nod["end"] - nod["start"]
        for i in range(4):
            t = nod["start"] + i * nod_duration / 4
            angle = 0.25 if i % 2 == 0 else -0.15
            add(t, f"Head nod {i+1}", lambda a=angle:
                self.pepper.setAngles("HeadPitch", a, 0.4))

        # Gaze's attention interval ends before the second speech ends.
        # We avoid issuing a conflicting head command during nodding.
        add(gaze["end"], "Gaze interval finished", lambda: None)

        add(nod["end"], "Head neutral", lambda:
            self.pepper.setAngles("HeadPitch", 0.0, 0.4))

        # Happy swirl begins after the greeting.
        add(swirl["start"], "Happy swirl", self.happy_swirl)

        return sorted(events, key=lambda item: item[0])

    def raise_arm(self):
        """Raise Pepper's right arm for waving."""
        self.pepper.setAngles("RShoulderPitch", -0.5, 0.5)
        self.pepper.setAngles("RShoulderRoll", -0.3, 0.5)
        self.pepper.setAngles("RElbowRoll", 1.0, 0.5)

    def lower_arm(self):
        """Lower only the right arm, preserving other movements."""
        self.pepper.setAngles("RShoulderPitch", 1.5, 0.5)
        self.pepper.setAngles("RShoulderRoll", -0.1, 0.5)
        self.pepper.setAngles("RElbowRoll", 0.8, 0.5)

    def play_speech(self, speech_id):
        """Play prepared speech audio without blocking robot movement."""
        filename = self.AUDIO_FILES[speech_id]
        process = subprocess.Popen(["afplay", filename])
        self.audio_processes.append(process)

    def happy_swirl(self):
        """Raise both arms and rotate Pepper around its vertical axis."""
        self.pepper.setAngles("LShoulderPitch", -0.3, 0.5)
        self.pepper.setAngles("RShoulderPitch", -0.3, 0.5)

        # Rotate one full revolution in the robot's coordinate frame.
        self.pepper.moveTo(0.0, 0.0, 6.28, _async=True)

    def run(self):
        """Execute scheduled BML events on the main thread."""
        events = self.build_schedule()
        start_time = time.monotonic()

        for scheduled_time, name, action in events:
            delay = start_time + scheduled_time - time.monotonic()

            if delay > 0:
                time.sleep(delay)

            print(f"{time.monotonic()-start_time:.2f}s: {name}",
                  flush=True)
            action()

        # Allow the swirl to complete before resetting.
        time.sleep(8)

        # Ensure any remaining audio has finished.
        for process in self.audio_processes:
            process.wait()
