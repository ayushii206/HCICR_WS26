"""Behaviour realiser: synchronises speech with gestures and drives the joints.

A gesture is a list of (time, pose) keyframes layered on the rest pose. It
starts together with the speech; looping gestures repeat until the speech ends.
Head yaw is a separate reactive channel that follows the visitor's face.
"""

REST = {
    # knee and hip roll must be commanded too, or the torso gives way after a bow
    "HeadPitch": -0.10, "HipPitch": -0.04, "HipRoll": 0.0, "KneePitch": 0.0,
    "LShoulderPitch": 1.55, "LShoulderRoll": 0.14, "LElbowYaw": -1.20,
    "LElbowRoll": -0.50, "LWristYaw": 0.0, "LHand": 0.4,
    "RShoulderPitch": 1.55, "RShoulderRoll": -0.14, "RElbowYaw": 1.20,
    "RElbowRoll": 0.50, "RWristYaw": 0.0, "RHand": 0.4,
}


def _right(pitch, roll, elbow_yaw, elbow_roll, wrist=0.0, hand=1.0):
    return {"RShoulderPitch": pitch, "RShoulderRoll": roll, "RElbowYaw": elbow_yaw,
            "RElbowRoll": elbow_roll, "RWristYaw": wrist, "RHand": hand}


def _left(pitch, roll, elbow_yaw, elbow_roll, wrist=0.0, hand=1.0):
    return {"LShoulderPitch": pitch, "LShoulderRoll": roll, "LElbowYaw": elbow_yaw,
            "LElbowRoll": elbow_roll, "LWristYaw": wrist, "LHand": hand}


_WAVE_OUT = _right(-0.35, -0.55, 1.35, 0.55)
_WAVE_IN = _right(-0.35, -0.55, 1.35, 1.45)
_WAVE = [(0.7, _WAVE_OUT), (1.05, _WAVE_IN), (1.4, _WAVE_OUT), (1.75, _WAVE_IN),
         (2.1, _WAVE_OUT), (2.45, _WAVE_IN), (3.2, {})]
_OPEN = {**_right(0.95, -0.30, 1.20, 0.85, 1.2), **_left(0.95, 0.30, -1.20, -0.85, -1.2)}

# name: (loops, keyframes)
GESTURES = {
    "wave": (False, _WAVE),
    "farewell": (False, [(0.8, {"HipPitch": -0.35, "HeadPitch": 0.25}), (1.5, {})]
                 + [(t + 1.5, pose) for t, pose in _WAVE]),
    "ask": (False, [(0.8, {**_OPEN, "HeadPitch": -0.18}), (2.4, {**_OPEN, "HeadPitch": -0.18}),
                    (3.2, {})]),
    "explain": (True, [(0.7, _right(0.80, -0.30, 1.30, 0.90, 1.0)), (1.5, {}),
                       (2.3, _left(0.80, 0.30, -1.30, -0.90, -1.0)), (3.1, {}),
                       (3.9, _OPEN), (4.7, {})]),
    "present": (False, [(0.9, {**_right(0.35, -1.20, 1.50, 0.15, 1.3), "HeadPitch": -0.15}),
                        (3.5, {**_right(0.35, -1.20, 1.50, 0.15, 1.3), "HeadPitch": -0.15}),
                        (4.4, {})]),
    "offer": (False, [(0.9, _left(0.35, 1.20, -1.50, -0.15, -1.3)),
                      (3.5, _left(0.35, 1.20, -1.50, -0.15, -1.3)), (4.4, {})]),
    "nod": (False, [(0.3, {"HeadPitch": 0.25}), (0.6, {"HeadPitch": -0.15}),
                    (0.9, {"HeadPitch": 0.25}), (1.2, {})]),
    "calm": (False, [(0.8, {**_right(0.80, -0.20, 1.20, 1.10, 1.5), **_left(0.80, 0.20, -1.20, -1.10, -1.5)}),
                     (2.5, {**_right(0.80, -0.20, 1.20, 1.10, 1.5), **_left(0.80, 0.20, -1.20, -1.10, -1.5)}),
                     (3.3, {})]),
    "wait": (False, [(0.9, {"HeadPitch": 0.05}), (2.5, {"HeadPitch": -0.20}), (3.2, {})]),
    "welcome": (False, [(0.7, _OPEN), (1.6, _OPEN), (2.3, {})]),
}


def gesture_pose(name, t):
    """Joint offsets from REST for gesture `name`, t seconds after its onset."""
    if name not in GESTURES:
        return dict(REST)
    loops, frames = GESTURES[name]
    if loops:
        t = t % frames[-1][0]
    previous_time, previous = 0.0, REST
    for time, offsets in frames:
        pose = {**REST, **offsets}
        if t <= time:
            a = (t - previous_time) / (time - previous_time)
            a = a * a * (3 - 2 * a)  # ease in and out
            return {j: previous[j] + a * (pose[j] - previous[j]) for j in REST}
        previous_time, previous = time, pose
    return dict(previous)


def gesture_length(name):
    loops, frames = GESTURES.get(name, (True, [(0.0, {})]))
    return 0.0 if loops else frames[-1][0]


class BehaviorRealizer:
    PAUSE_AFTER_SPEECH = 0.4

    def __init__(self, robot, speaker):
        self.robot, self.speaker = robot, speaker
        self.gesture, self.text = None, ""
        self._onset = self._speech_end = self._busy_until = 0.0
        self._head_yaw = 0.0

    def execute(self, command, now):
        if command[0] == "stop":
            self.speaker.stop(now)
            self.gesture, self.text = None, ""
            self._speech_end = self._busy_until = now
            return
        _, text, gesture = command
        duration = self.speaker.say(text, now)
        self.text, self.gesture, self._onset = text, gesture, now
        self._speech_end = now + duration
        self._busy_until = now + max(duration + self.PAUSE_AFTER_SPEECH, gesture_length(gesture))

    def busy(self, now):
        return now < self._busy_until

    def speaking(self, now):
        return now < self._speech_end

    def update(self, now, dt, percept):
        if self.gesture and now >= self._busy_until:
            self.gesture = None
        pose = gesture_pose(self.gesture, now - self._onset)
        # reactive layer: look towards the face, bypassing the dialogue state
        if percept.present:
            target = max(-0.6, min(0.6, -0.55 * percept.face_x))
            self._head_yaw += (target - self._head_yaw) * min(1.0, 4.0 * dt)
        pose["HeadYaw"] = self._head_yaw
        self.robot.set_joints(pose)
        self.robot.step(dt)
