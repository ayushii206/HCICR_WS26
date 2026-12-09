"""EngageBot: Main application entry point."""

import argparse
from concurrent.futures import ThreadPoolExecutor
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

    def __init__(self, behavior, speech_input=None):
        self.detector = FaceDetector()
        self.behavior = behavior
        self.speech_input = speech_input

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
        speech_executor = None
        speech_future = None
        keyboard_enabled = self.speech_input is None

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
                 "Speak when listening starts"
                 if self.speech_input is not None
                 else "Respond in Terminal"]
            )

            cv2.waitKey(1)

            print(f"Response window: {self.RESPONSE_TIMEOUT:.0f} seconds.")

            started = time.monotonic()

            if self.speech_input is not None:
                print("[Perception] Speech response mode.")
                speech_executor = ThreadPoolExecutor(max_workers=1)
                speech_future = speech_executor.submit(
                    self.speech_input.listen
                )
            else:
                print("Click Terminal and press Enter after typing.")
                print("Visitor: ", end="", flush=True)

            while True:
                elapsed = time.monotonic() - started

                if (
                    not response_received
                    and speech_future is not None
                    and speech_future.done()
                ):
                    try:
                        response = speech_future.result()
                    except Exception as exc:
                        print(f"[Speech] Recognition unavailable: {exc}")
                        response = None

                    speech_future = None

                    if response:
                        response_received = True
                        print(
                            f"[Perception] Spoken response captured "
                            f"after {elapsed:.1f}s: {response!r}",
                            flush=True
                        )
                    else:
                        keyboard_enabled = True
                        print("[Speech] Switching to keyboard fallback.")
                        print("Visitor: ", end="", flush=True)

                if not response_received and keyboard_enabled:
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

            if speech_executor is not None:
                speech_executor.shutdown(
                    wait=True,
                    cancel_futures=True
                )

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

    parser.add_argument(
        "--speech",
        action="store_true",
        help="Enable offline speech input with keyboard fallback."
    )

    args = parser.parse_args()

    print("=" * 60)
    print("ENGAGEBOT")
    print("An Adaptive Social Robot for Personalized Museum Experiences")
    print("Every visitor, a unique experience.")
    print("=" * 60)

    speech_input = None

    if args.speech:
        try:
            from speech_input import SpeechInput
            speech_input = SpeechInput()
        except Exception as exc:
            print(f"[Speech] Initialization failed: {exc}")
            print("[Speech] Continuing in keyboard mode.")

    print(
        "[EngageBot] Input mode:",
        "Speech + keyboard fallback"
        if speech_input is not None
        else "Keyboard"
    )

    robot = PepperRobot()

    try:
        robot.start()

        behavior = MultimodalBehavior(robot)
        perception = VisitorPerception(
            behavior,
            speech_input=speech_input
        )

        observer = (
            controlled_engagement(args.engagement_demo)
            if args.engagement_demo
            else perception.observe_engagement
        )

        controller = InteractionController(
            behavior=behavior,
            wait_for_visitor=perception.wait_for_visitor,
            observe_engagement=observer,
            read=(
                speech_input.read
                if speech_input is not None
                else input
            )
        )

        result = controller.run()

        if result is not None:
            print("\n" + "=" * 60)
            print("ENGAGEBOT - INTERACTION SUMMARY")
            print("=" * 60)

            for key, value in result["preferences"].items():
                print(f"{key:22s}: {value}")

            print(f"Recommended exhibit   : {result['exhibit']}")
            print("Selected topic         :", result["topic"])
            print("Topic status           :", result["topic_status"])
            print("Interaction outcome    :", result["outcome"])
            print(f"Estimated engagement  : {result['engagement']}")
            print(f"Adaptive behavior     : {result['behavior']}")
            print(f"Final state           : {controller.state}")

            if result["outcome"] == "declined":
                print("INTERACTION ENDED POLITELY")
            else:
                print("INTERACTION COMPLETED SUCCESSFULLY")

            input("Press Enter to close EngageBot...")

    except KeyboardInterrupt:
        print("\n[EngageBot] Interaction interrupted.")

    finally:
        robot.close()


if __name__ == "__main__":
    main()
