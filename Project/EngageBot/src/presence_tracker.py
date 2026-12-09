"""EngageBot: Stable visitor presence tracking."""

import time

import cv2

from face_detection import FaceDetector


class PresenceTracker:
    """Filter temporary face detection errors using time thresholds."""

    def __init__(self, confirmation_time=0.5, loss_timeout=2.0):
        self.confirmation_time = confirmation_time
        self.loss_timeout = loss_timeout

        self.present = False
        self.first_seen = None
        self.missing_since = None
        self.state = "WAITING"

    def update(self, detected, now=None):
        """Update visitor presence using a new detection result."""

        now = time.monotonic() if now is None else now

        if detected:
            self.missing_since = None

            if self.first_seen is None:
                self.first_seen = now

            if now - self.first_seen >= self.confirmation_time:
                self.present = True

            self.state = (
                "CONFIRMED" if self.present else "CONFIRMING"
            )

        else:
            self.first_seen = None

            if self.present:
                if self.missing_since is None:
                    self.missing_since = now

                missing_duration = now - self.missing_since

                if missing_duration >= self.loss_timeout:
                    self.present = False
                    self.state = "ABSENT"
                else:
                    self.state = "TEMPORARY_LOSS"
            else:
                self.state = "WAITING"

        return self.present


def main():
    """Demonstrate stable visitor presence using the webcam."""

    detector = FaceDetector()
    tracker = PresenceTracker()
    camera = cv2.VideoCapture(0)

    previous_state = None

    try:
        if not camera.isOpened():
            raise RuntimeError("Could not access webcam.")

        print("[EngageBot] Presence tracker started.")
        print("Press Q to exit.")

        while True:
            success, frame = camera.read()

            if not success:
                raise RuntimeError("Could not read webcam frame.")

            frame = cv2.flip(frame, 1)
            face = detector.primary_face(frame)

            detected = face is not None
            present = tracker.update(detected)

            if tracker.state != previous_state:
                print(
                    f"[Presence] {tracker.state} | "
                    f"Visitor present: {present}",
                    flush=True
                )
                previous_state = tracker.state

            if detected:
                x, y, w, h = face

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

            colors = {
                "WAITING": (0, 0, 255),
                "CONFIRMING": (0, 255, 255),
                "CONFIRMED": (0, 255, 0),
                "TEMPORARY_LOSS": (0, 165, 255),
                "ABSENT": (0, 0, 255)
            }

            cv2.rectangle(
                frame, (0, 0), (frame.shape[1], 120),
                (25, 25, 25), -1
            )

            messages = [
                "EngageBot - Stable Face Detection",
                f"Raw detection: {detected}",
                f"State: {tracker.state} | Present: {present}"
            ]

            for index, message in enumerate(messages):
                cv2.putText(
                    frame,
                    message,
                    (15, 30 + index * 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    colors[tracker.state]
                    if index == 2 else (255, 255, 255),
                    2
                )

            cv2.imshow("EngageBot - Presence Tracker", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("[EngageBot] Presence tracker stopped.")


if __name__ == "__main__":
    main()
