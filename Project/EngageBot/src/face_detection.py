"""EngageBot: Webcam-based visitor face detection."""

import cv2


class FaceDetector:
    """Detect visitor faces from webcam frames."""

    def __init__(self):
        cascade_path = (
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        self.detector = cv2.CascadeClassifier(cascade_path)

        if self.detector.empty():
            raise RuntimeError("Could not load face detector.")

    def detect(self, frame):
        """Return bounding boxes of detected faces."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)

        return self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(60, 60)
        )

    def primary_face(self, frame):
        """Return the largest detected face, or None."""
        faces = self.detect(frame)

        if len(faces) == 0:
            return None

        return max(faces, key=lambda face: face[2] * face[3])


def main():
    """Demonstrate real-time visitor detection."""
    detector = FaceDetector()
    camera = cv2.VideoCapture(0)

    try:
        if not camera.isOpened():
            raise RuntimeError("Could not access webcam.")

        print("[EngageBot] Webcam initialized.")
        print("Press Q in the camera window to exit.")

        previous_presence = None

        while True:
            success, frame = camera.read()

            if not success:
                raise RuntimeError("Could not read webcam frame.")

            frame = cv2.flip(frame, 1)
            face = detector.primary_face(frame)
            present = face is not None

            if present != previous_presence:
                print(
                    "[Perception] Visitor detected."
                    if present
                    else "[Perception] No visitor detected.",
                    flush=True
                )
                previous_presence = present

            if present:
                x, y, w, h = face

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                status = "Visitor detected"
                color = (0, 255, 0)
            else:
                status = "Waiting for visitor"
                color = (0, 0, 255)

            cv2.putText(
                frame,
                "EngageBot - Face Detection",
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                status,
                (15, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

            cv2.imshow("EngageBot Perception", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("[EngageBot] Webcam released.")


if __name__ == "__main__":
    main()
