"""HCICR Assignment 2: BML-based Pepper behaviour realizer."""

import subprocess
import math
import pybullet
import time
from behavior import BEHAVIORS


class BehaviorRealizer:
    """Schedule multimodal behaviours using their BML dictionary timings."""

    def __init__(self, pepper):
        self.pepper = pepper
        self.audio_processes = []
        self.behaviors = {
            b["id"]: b for b in BEHAVIORS["behaviors"]
        }

    def move_joints(self, angles, speed=0.6):
        """Send joint movements from the main simulation thread."""
        for joint, angle in angles.items():
            self.pepper.setAngles(joint, angle, speed)

    def play_audio(self, filename):
        """Start speech without blocking robot movements."""
        process = subprocess.Popen(["afplay", filename])
        self.audio_processes.append(process)

    def build_events(self):
        """Construct a time-ordered event schedule from the BML dictionary."""
        events = []

        def add(t, name, action):
            events.append((t, name, action))

        gaze = self.behaviors["gaze1"]
        wave = self.behaviors["wave1"]
        speech1 = self.behaviors["speech1"]
        speech2 = self.behaviors["speech2"]
        nod = self.behaviors["nod1"]
        swirl = self.behaviors["swirl1"]

        # Begin looking toward the human.
        add(gaze["start"], "Gaze at human",
            lambda: self.move_joints({"HeadPitch": -0.25}, 0.35))

        # Raise right arm and begin waving with the first spoken greeting.
        add(wave["start"], "Raise right arm",
            lambda: self.move_joints({
                "RShoulderPitch": -0.5,
                "RShoulderRoll": -0.65,
                "RElbowRoll": 1.1
            }, 0.65))

        add(speech1["start"], "Say Hello",
            lambda: self.play_audio("hello.mp3"))

        # Alternate forearm positions during the wave.
        duration = wave["end"] - wave["start"]
        for i in range(4):
            t = wave["start"] + 0.45 + i * (duration - 0.55) / 4
            angle = 0.45 if i % 2 == 0 else 1.2
            add(t, f"Wave movement {i+1}",
                lambda a=angle: self.move_joints({
                    "RElbowRoll": a
                }, 0.8))

        add(wave["end"], "Finish waving",
            lambda: self.move_joints({
                "RShoulderPitch": 1.4,
                "RShoulderRoll": -0.15,
                "RElbowRoll": 0.8
            }, 0.5))

        # Start the second greeting and head nod together.
        add(speech2["start"], "Say Glad to see you",
            lambda: self.play_audio("glad_to_see_you.mp3"))

        # Gaze remains directed toward the person at the
        # beginning of the second sentence. Head pitch is
        # then used for nodding, rather than issuing conflicting
        # commands from separate threads.
        nod_duration = nod["end"] - nod["start"]
        for i, angle in enumerate([0.22, -0.20, 0.22, -0.20]):
            add(nod["start"] + i * nod_duration / 4,
                f"Nod movement {i+1}",
                lambda a=angle: self.move_joints({
                    "HeadPitch": a
                }, 0.7))

        add(gaze["end"], "End gaze interval", lambda: None)

        add(nod["end"], "Finish nodding",
            lambda: self.move_joints({"HeadPitch": 0.0}, 0.5))

        # Raise arms and rotate after the greeting.
        add(swirl["start"], "Happy swirl begins",
            lambda: self.move_joints({
                "LShoulderPitch": -0.5,
                "RShoulderPitch": -0.5,
                "LShoulderRoll": 0.4,
                "RShoulderRoll": -0.4
            }, 0.6))

        # Start rotating using angular velocity instead of moveTo().
        add(swirl["start"] + 0.7, "Start rotation",
            lambda: self.rotate_visual(
                swirl["end"] - swirl["start"] - 0.7
            ))

        return sorted(events, key=lambda event: event[0])

    def rotate_visual(self, duration):
        """Visually rotate Pepper without qiBullet's crashing base controller.

        This directly updates the simulated root pose and is not a
        physically driven wheel motion.
        """
        body_id = self.pepper.getRobotModel()

        position, orientation = pybullet.getBasePositionAndOrientation(
            body_id
        )
        roll, pitch, initial_yaw = pybullet.getEulerFromQuaternion(
            orientation
        )

        steps = max(1, int(duration * 30))

        for i in range(steps + 1):
            fraction = i / steps
            yaw = initial_yaw + 2 * math.pi * fraction

            quaternion = pybullet.getQuaternionFromEuler(
                [roll, pitch, yaw]
            )

            pybullet.resetBasePositionAndOrientation(
                body_id, position, quaternion
            )
            time.sleep(duration / steps)

    def run(self):
        """Execute the scheduled multimodal behaviours."""
        events = self.build_events()
        start = time.monotonic()

        for scheduled, name, action in events:
            remaining = start + scheduled - time.monotonic()
            if remaining > 0:
                time.sleep(remaining)

            print(f"{time.monotonic()-start:.2f}s: {name}", flush=True)
            action()

        # Allow the base rotation to finish before resetting.
        time.sleep(1)

        for process in self.audio_processes:
            process.wait()
