"""
HCICR Assignment 2 - BML driven Pepper BehaviorRealizer.

Extends Assignment 1's waving and speech implementation.
Robot commands run on the main thread for macOS compatibility.
"""

import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
import time

import pybullet

from behavior import BEHAVIORS
from bml_scheduler import BMLScheduler


class BehaviorRealizer:
    """Interpret scheduled BML events and execute Pepper behaviours."""

    def __init__(self, pepper):
        """Initialize the robot, scheduler and active behaviours."""
        self.pepper = pepper
        self.specification = BEHAVIORS
        self.scheduler = BMLScheduler(self.specification)
        self.active = {}
        self.audio_processes = []
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.rotation_origin = None

    def set_joints(self, angles, speed=0.6):
        """Command Pepper's joints from the main simulation thread."""
        for joint, angle in angles.items():
            self.pepper.setAngles(joint, angle, speed)

    def start_behavior(self, b):
        """Dispatch a BML start event by behaviour type."""
        kind = b["type"]
        self.active[b["id"]] = b
        print(f"START {b['id']} ({kind})", flush=True)

        if kind == "gaze":
            if b.get("target") != "human":
                raise ValueError("Only human gaze target is supported")
            self.set_joints({"HeadPitch": -0.25}, 0.35)

        elif kind == "gesture":
            if b.get("lexeme") != "WAVE" or b.get("hand") != "RIGHT":
                raise ValueError("Unsupported gesture")

            self.set_joints({
                "RShoulderPitch": -0.5,
                "RShoulderRoll": -0.65,
                "RElbowRoll": 1.1
            })

        elif kind == "speech":
            audio_map = {
                "Hello!": "hello.mp3",
                "Glad to see you!!": "glad_to_see_you.mp3"
            }

            filename = audio_map.get(b.get("text"))
            if filename is None:
                raise ValueError("No audio file for speech text")

            # Speech runs concurrently without calling PyBullet.
            self.audio_processes.append(
                self.executor.submit(
                    subprocess.run,
                    ["afplay", filename],
                    check=True
                )
            )

        elif kind == "head":
            if b.get("lexeme") != "NOD":
                raise ValueError("Unsupported head movement")

        elif kind == "posture":
            if b.get("stance") != "HAPPY_SWIRL":
                raise ValueError("Unsupported posture")

            self.set_joints({
                "LShoulderPitch": -0.5,
                "RShoulderPitch": -0.5,
                "LShoulderRoll": 0.4,
                "RShoulderRoll": -0.4
            })

            body = self.pepper.getRobotModel()
            pos, quat = pybullet.getBasePositionAndOrientation(body)
            roll, pitch, yaw = pybullet.getEulerFromQuaternion(quat)
            self.rotation_origin = (body, pos, roll, pitch, yaw)

        else:
            raise ValueError(f"Unsupported BML behaviour: {kind}")

    def end_behavior(self, b):
        """Handle a BML end event and release controlled joints."""
        kind = b["type"]

        if kind == "gesture":
            self.set_joints({
                "RShoulderPitch": 1.4,
                "RShoulderRoll": -0.15,
                "RElbowRoll": 0.8,
                "RWristYaw": 0.0
            }, 0.5)

        elif kind == "head":
            self.set_joints({"HeadPitch": 0.0}, 0.5)

        elif kind == "posture":
            self.rotation_origin = None

        # Gaze ends without a neutral head command because
        # the nod already controls HeadPitch at that moment.
        self.active.pop(b["id"], None)
        print(f"END   {b['id']} ({kind})", flush=True)

    def update_active(self, elapsed):
        """Continuously update gestures within their BML intervals."""
        active_types = {b["type"] for b in self.active.values()}

        for b in list(self.active.values()):
            if b["type"] == "gesture":
                # Smooth right-hand greeting wave.
                # Three cycles across the scheduled BML interval.
                duration = b["end"] - b["start"]
                fraction = min(1.0, max(
                    0.0, (elapsed - b["start"]) / duration
                ))

                phase = 6 * math.pi * fraction

                # Oscillate the elbow within a moderate range.
                elbow_angle = 0.80 + 0.35 * math.sin(phase)

                # Add a small wrist rotation for expressiveness.
                wrist_angle = 0.35 * math.sin(phase)

                self.set_joints({
                    "RElbowRoll": elbow_angle,
                    "RWristYaw": wrist_angle
                }, 0.85)

            elif b["type"] == "head":
                duration = b["end"] - b["start"]
                fraction = min(1.0, max(
                    0.0, (elapsed - b["start"]) / duration
                ))

                # Smooth up down head movement.
                pitch = 0.05 + 0.22 * math.sin(
                    4 * math.pi * fraction
                )
                self.pepper.setAngles("HeadPitch", pitch, 0.7)

            elif b["type"] == "posture" and self.rotation_origin:
                body, pos, roll, pitch, yaw0 = self.rotation_origin
                duration = b["end"] - b["start"]
                fraction = min(1.0, max(
                    0.0, (elapsed - b["start"]) / duration
                ))

                # Visual rotation: direct base pose update.
                # Avoids qiBullet's crashing base controller.
                yaw = yaw0 + 2 * math.pi * fraction
                quat = pybullet.getQuaternionFromEuler(
                    [roll, pitch, yaw]
                )
                pybullet.resetBasePositionAndOrientation(
                    body, pos, quat
                )

    def run(self):
        """Execute all BML events in chronological order."""
        events = self.scheduler.build_events()
        start = time.monotonic()
        index = 0
        tick = 1.0 / 30.0

        while index < len(events):
            elapsed = time.monotonic() - start

            while index < len(events) and events[index]["time"] <= elapsed:
                event = events[index]
                b = event["behavior"]

                print(f'{elapsed:.2f}s', end=": ", flush=True)

                if event["event"] == "start":
                    self.start_behavior(b)
                else:
                    self.end_behavior(b)

                index += 1

            self.update_active(elapsed)
            time.sleep(tick)

        try:
            for future in self.audio_processes:
                future.result()
        finally:
            self.executor.shutdown(wait=True)

        print("All BML behaviours completed.", flush=True)
