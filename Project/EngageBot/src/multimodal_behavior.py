"""EngageBot: Coordinated speech and social robot gestures."""

import math
import subprocess
import time

from pepper_robot import PepperRobot


class MultimodalBehavior:
    """Coordinate dynamic speech with Pepper's social gestures."""

    DURATIONS = {
        "none": 0.0,
        "wave": 2.5,
        "nod": 1.5,
        "present": 3.0
    }

    def __init__(self, robot):
        self.robot = robot

    def _prepare_gesture(self, gesture):
        """Move Pepper into the initial gesture pose."""

        if gesture == "wave":
            self.robot.set_joints({
                "RShoulderPitch": -0.5,
                "RShoulderRoll": -0.65,
                "RElbowRoll": 1.1
            })

        elif gesture == "present":
            self.robot.set_joints({
                "LShoulderPitch": 0.15,
                "RShoulderPitch": 0.15,
                "LShoulderRoll": 0.40,
                "RShoulderRoll": -0.40,
                "LElbowRoll": -0.65,
                "RElbowRoll": 0.65
            })

    def _update_gesture(self, gesture, fraction):
        """Update gesture motion on the main simulation thread."""

        if gesture == "wave":
            phase = 6 * math.pi * fraction

            self.robot.set_joints({
                "RElbowRoll": 0.80 + 0.35 * math.sin(phase),
                "RWristYaw": 0.35 * math.sin(phase)
            }, 0.85)

        elif gesture == "nod":
            pitch = 0.05 + 0.22 * math.sin(
                4 * math.pi * fraction
            )

            self.robot.set_joints({
                "HeadPitch": pitch
            }, 0.7)

        elif gesture == "present":
            movement = 0.15 * math.sin(
                2 * math.pi * fraction
            )

            self.robot.set_joints({
                "LShoulderPitch": 0.15 + movement,
                "RShoulderPitch": 0.15 + movement
            }, 0.5)

    def perform(self, text, gesture="none"):
        """Speak a sentence while executing the selected gesture."""

        if gesture not in self.DURATIONS:
            raise ValueError(f"Unknown gesture: {gesture}")

        print(f"\n[EngageBot] {text}", flush=True)
        print(f"[Behavior] START: {gesture}", flush=True)

        duration = self.DURATIONS[gesture]

        # Speech runs asynchronously.
        # Robot motion stays on the main thread.
        speech = subprocess.Popen([
            "say", "-r", "165", text
        ])

        try:
            self._prepare_gesture(gesture)
            start = time.monotonic()

            while True:
                elapsed = time.monotonic() - start

                if elapsed < duration:
                    fraction = elapsed / duration
                    self._update_gesture(gesture, fraction)

                if elapsed >= duration and speech.poll() is not None:
                    break

                time.sleep(1.0 / 30.0)

            if speech.returncode != 0:
                raise RuntimeError("Speech playback failed.")

        finally:
            if speech.poll() is None:
                speech.terminate()
                speech.wait()

            if gesture != "none":
                self.robot.reset_posture()

        print(f"[Behavior] COMPLETE: {gesture}", flush=True)

    def greet(self):
        """Welcome a museum visitor with speech and waving."""

        self.perform(
            "Hello! Welcome to the museum. "
            "I am EngageBot, your personalized museum guide.",
            gesture="wave"
        )

    def acknowledge(self):
        """Acknowledge the visitor's preferences."""

        self.perform(
            "Wonderful! Thank you for sharing your preferences.",
            gesture="nod"
        )

    def explain(self, text):
        """Present an exhibit using illustrative arm movements."""

        self.perform(text, gesture="present")

    def farewell(self):
        """Conclude the interaction politely."""

        self.perform(
            "Thank you for visiting the museum. "
            "Enjoy exploring, and have a wonderful day. Goodbye!",
            gesture="wave"
        )


def main():
    """Demonstrate EngageBot's multimodal social behaviors."""

    robot = PepperRobot()

    try:
        robot.start()
        behavior = MultimodalBehavior(robot)

        input("\nPress Enter to demonstrate greeting...")
        behavior.greet()

        input("\nPress Enter to demonstrate acknowledgment...")
        behavior.acknowledge()

        input("\nPress Enter to demonstrate exhibit explanation...")
        behavior.explain(
            "I recommend our technology exhibit. "
            "Here you can explore the fascinating world "
            "of robotics and artificial intelligence."
        )

        input("\nPress Enter to demonstrate farewell...")
        behavior.farewell()

        print("\nALL MULTIMODAL BEHAVIORS COMPLETED")
        input("Press Enter to close the simulation...")

    finally:
        robot.close()


if __name__ == "__main__":
    main()
