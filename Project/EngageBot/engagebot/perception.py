"""Sensor side: webcam face perception, or a scripted visitor for repeatable runs."""
import json
from dataclasses import dataclass


@dataclass
class Percept:
    present: bool = False
    gaze_toward: bool = False
    face_x: float = 0.0  # -1 (image left) .. 1 (image right)
    frame: object = None  # BGR webcam image, if any


def head_orientation(landmarks):
    """True if the head points roughly at the camera, from Face Mesh landmarks.

    Uses where the nose tip sits between the face edges (yaw) and between
    forehead and chin (pitch). Head orientation stands in for eye gaze.
    """
    nose, left, right = landmarks[1], landmarks[234], landmarks[454]
    top, chin = landmarks[10], landmarks[152]
    yaw = (nose.x - left.x) / max(right.x - left.x, 1e-6)
    pitch = (nose.y - top.y) / max(chin.y - top.y, 1e-6)
    return 0.33 <= yaw <= 0.67 and 0.40 <= pitch <= 0.75


class WebcamPerception:
    def __init__(self, source=0):
        import cv2
        import mediapipe as mp

        self.cv2 = cv2
        self.capture = cv2.VideoCapture(source)
        if not self.capture.isOpened():
            raise RuntimeError(f"Cannot open camera {source!r}")
        self.mesh = mp.solutions.face_mesh.FaceMesh(max_num_faces=1,
                                                    min_detection_confidence=0.5,
                                                    min_tracking_confidence=0.5)

    def analyse(self, frame):
        result = self.mesh.process(self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB))
        if not result.multi_face_landmarks:
            return Percept(frame=frame)
        landmarks = result.multi_face_landmarks[0].landmark
        return Percept(True, head_orientation(landmarks), 2 * landmarks[1].x - 1, frame)

    def read(self):
        ok, frame = self.capture.read()
        return self.analyse(frame) if ok else Percept()

    def close(self):
        self.capture.release()


class ScriptedVisitor:
    """Plays a scenario file: what the visitor does and says, and when.

    Replies are consumed one per question, matched on the controller state.
    Cues are tied to the n-th explanation segment, so they stay valid when
    speech durations change.
    """

    REPLY_DELAY = 0.9

    def __init__(self, path):
        with open(path, encoding="utf-8") as handle:
            self.script = json.load(handle)
        self.replies = list(self.script.get("replies", []))
        self.gaze = "toward"
        self._lost_until = 0.0
        self._segments = 0
        self._counted = set()
        self._cues = []  # (due time, cue)
        self._listening = None
        self._speaking = None  # (start, end, text)

    def read(self, now):
        for due, cue in [c for c in self._cues if c[0] <= now]:
            self._cues.remove((due, cue))
            self.gaze = cue.get("gaze", self.gaze)
            self._lost_until = max(self._lost_until, now + cue.get("lose_face", 0))
        present = now >= self.script.get("arrive_at", 1.0) and now >= self._lost_until
        return Percept(present, present and self.gaze == "toward", 0.45 if self.gaze == "away" else 0.0)

    def on_robot_says(self, controller, text, now):
        action = controller.action
        # count each explanation segment once (not replays or interruption lines)
        if controller.state != "EXPLAIN" or getattr(action, "text", None) != text \
                or action in self._counted:
            return
        self._counted.add(action)
        self._segments += 1
        for cue in self.script.get("cues", []):
            if cue["segment"] == self._segments:
                self._cues.append((now + cue.get("after", 0.0), cue))

    def listen(self, controller, now, speaker, busy):
        """Return an utterance once the visitor has finished saying it."""
        from .controller import Listen

        action = controller.action
        if isinstance(action, Listen) and not busy and not controller.paused \
                and action is not self._listening and self._speaking is None:
            self._listening = action
            if self.replies and self.replies[0]["state"] == controller.state:
                reply = self.replies.pop(0)
                self.gaze = reply.get("gaze", self.gaze)
                if reply.get("say"):
                    start = now + self.REPLY_DELAY
                    self._speaking = (start, start + speaker.say(reply["say"], start), reply["say"])
        if self._speaking and now >= self._speaking[1]:
            text, self._speaking = self._speaking[2], None
            return text
        return None

    def current_line(self, now):
        """What the visitor is saying right now, for the subtitle."""
        if self._speaking and now >= self._speaking[0]:
            return self._speaking[2]
        return None

    def close(self):
        pass
