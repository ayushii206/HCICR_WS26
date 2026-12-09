"""EngageBot: Main application entry point."""

import argparse
import select
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent / "src")
)

from pepper_robot import PepperRobot
from multimodal_behavior import MultimodalBehavior
from face_detection import FaceDetector
from presence_tracker import PresenceTracker
from language_filter import LanguageFilter
from interaction_controller import InteractionController


class VisitorPerception:
    """Collect live visitor observations from the webcam."""

    RESPONSE_TIMEOUT = 20.0
    MIN_OBSERVATION_TIME = 3.0
    LONG_INTERACTION_THRESHOLD = 60.0

    def __init__(self, behavior):
        self.detector = FaceDetector()
        self.behavior = behavior

    @staticmethod
    def open_camera():
        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            camera.release()
            raise RuntimeError("Could not access webcam.")

        return camera

    @staticmethod
    def display(frame, face, messages):
        """Display webcam observations and interaction status."""

        if face is not None:
            x, y, w, h = face

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        cv2.rectangle(
            frame,
            (0, 0),
            (frame.shape[1], 35 * len(messages) + 10),
            (25, 25, 25),
            -1
        )

        for index, message in enumerate(messages):
            cv2.putText(
                frame,
                message,
                (15, 30 + index * 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2
            )

        cv2.imshow("EngageBot - Visitor Perception", frame)

    def wait_for_visitor(self):
        """Wait until stable visitor presence is confirmed."""

        tracker = PresenceTracker()
        camera = self.open_camera()

        print("\n[Perception] Waiting for a visitor.")
        print("Look at the webcam. Press Q to cancel.")

        previous_state = None

        try:
            while True:
                success, frame = camera.read()

                if not success:
                    raise RuntimeError("Camera frame unavailable.")

                frame = cv2.flip(frame, 1)
                face = self.detector.primary_face(frame)

                present = tracker.update(face is not None)

                if tracker.state != previous_state:
                    print(f"[Presence] {tracker.state}")
                    previous_state = tracker.state

                self.display(
                    frame,
                    face,
                    [
                        "EngageBot - Visitor Detection",
                        f"Presence: {tracker.state}"
                    ]
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    return False

                if present:
                    print("[Perception] Visitor confirmed.")
                    time.sleep(0.5)
                    return True

        finally:
            camera.release()
            cv2.destroyAllWindows()
            cv2.waitKey(1)

    def observe_engagement(self, started_at):
        """Collect approximate orientation and response evidence."""

        camera = self.open_camera()

        frontal_frames = 0
        total_frames = 0
        response = None
        response_received = False

        print("\n[Perception] Observing engagement cues.")

        try:
            success, frame = camera.read()

            if not success:
                raise RuntimeError("Camera frame unavailable.")

            frame = cv2.flip(frame, 1)

            self.display(
                frame,
                self.detector.primary_face(frame),
                ["EngageBot - Engagement Observation",
                 "Respond in Terminal"]
            )

            cv2.waitKey(1)

            print("Click Terminal and press Enter after typing.")
            print(f"Response window: {self.RESPONSE_TIMEOUT:.0f} seconds.")
            print("Visitor: ", end="", flush=True)

            started = time.monotonic()

            while True:
                elapsed = time.monotonic() - started

                if not response_received:
                    ready, _, _ = select.select(
                        [sys.stdin], [], [], 0
                    )

                    if ready:
                        response = input().strip()
                        response_received = True

                        print(
                            f"[Perception] Response captured "
                            f"after {elapsed:.1f}s: {response!r}",
                            flush=True
                        )

                if elapsed >= self.RESPONSE_TIMEOUT:
                    break

                success, frame = camera.read()

                if success:
                    frame = cv2.flip(frame, 1)
                    face = self.detector.primary_face(frame)

                    total_frames += 1

                    if face is not None:
                        frontal_frames += 1

                    remaining = max(
                        0, self.RESPONSE_TIMEOUT - elapsed
                    )

                    self.display(
                        frame,
                        face,
                        [
                            "EngageBot - Engagement Observation",
                            f"Frontal face: {face is not None}",
                            f"Time remaining: {remaining:.1f}s",
                            f"Response received: {response_received}"
                        ]
                    )

                    cv2.waitKey(1)

                if (
                    response_received
                    and elapsed >= self.MIN_OBSERVATION_TIME
                ):
                    break

        finally:
            camera.release()
            cv2.destroyAllWindows()
            cv2.waitKey(1)

        frontal_ratio = (
            frontal_frames / total_frames
            if total_frames
            else 0.0
        )

        # A frontal face is only an orientation proxy.
        # Missing detection does not prove that gaze is away.
        gaze = (
            "Toward Robot"
            if frontal_ratio >= 0.60
            else None
        )

        if response and LanguageFilter.is_abusive(response):
            self.behavior.perform(
                LanguageFilter.polite_response()
            )
            response_behavior = None

        elif response:
            response_behavior = "Responsive"

        else:
            response_behavior = "Unresponsive"
            print("\n[Perception] No response received.")

        interaction_duration = time.monotonic() - started_at

        duration = (
            "Long"
            if interaction_duration >= self.LONG_INTERACTION_THRESHOLD
            else "Short"
        )

        print(f"\n[Perception] Frontal face ratio: {frontal_ratio:.1%}")
        print(f"[Perception] Interaction duration: {interaction_duration:.1f}s")

        return {
            "gaze": gaze,
            "response": response_behavior,
            "duration": duration
        }


def controlled_engagement(scenario):
    """Provide explicit simulated evidence for demonstration."""

    scenarios = {
        "high": {
            "gaze": "Toward Robot",
            "response": "Responsive",
            "duration": "Long"
        },
        "medium": {
            "gaze": "Away",
            "response": "Responsive",
            "duration": "Short"
        },
        "low": {
            "gaze": "Away",
            "response": "Unresponsive",
            "duration": "Short"
        }
    }

    def observe(started_at):
        print(f"\n[DEMO] Controlled engagement scenario: {scenario}")
        print("[DEMO] Using simulated engagement evidence.")
        return scenarios[scenario].copy()

    return observe


def main():
    parser = argparse.ArgumentParser(
        description="EngageBot - Personalized Museum Guide"
    )

    parser.add_argument(
        "--engagement-demo",
        choices=["high", "medium", "low"],
        help="Use controlled engagement evidence for demonstration."
    )

    args = parser.parse_args()

    print("=" * 60)
    print("ENGAGEBOT")
    print("An Adaptive Social Robot for Personalized Museum Experiences")
    print("Every visitor, a unique experience.")
    print("=" * 60)

    robot = PepperRobot()

    try:
        robot.start()

        behavior = MultimodalBehavior(robot)
        perception = VisitorPerception(behavior)

        observer = (
            controlled_engagement(args.engagement_demo)
            if args.engagement_demo
            else perception.observe_engagement
        )

        controller = InteractionController(
            behavior=behavior,
            wait_for_visitor=perception.wait_for_visitor,
            observe_engagement=observer
        )

        result = controller.run()

        if result is not None:
            print("\n" + "=" * 60)
            print("ENGAGEBOT - INTERACTION SUMMARY")
            print("=" * 60)

            for key, value in result["preferences"].items():
                print(f"{key:22s}: {value}")

            print(f"Recommended exhibit   : {result['exhibit']}")
            print(f"Estimated engagement  : {result['engagement']}")
            print(f"Adaptive behavior     : {result['behavior']}")
            print(f"Final state           : {controller.state}")

            print("\nINTERACTION COMPLETED SUCCESSFULLY")

            input("Press Enter to close EngageBot...")

    except KeyboardInterrupt:
        print("\n[EngageBot] Interaction interrupted.")

    finally:
        robot.close()


if __name__ == "__main__":
    main()
