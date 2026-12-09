"""Physics check on the simulated Pepper; skipped where qiBullet is not set up."""
import pytest

pytest.importorskip("qibullet")
from qibullet.tools import _check_resources_installed  # noqa: E402

from engagebot.behavior import GESTURES, REST, gesture_pose  # noqa: E402
from engagebot.robot import PepperSim  # noqa: E402


@pytest.mark.skipif(not _check_resources_installed(), reason="Pepper meshes not installed")
def test_robot_stands_up_again_after_every_gesture():
    sim = PepperSim(gui=False)
    try:
        for name in GESTURES:
            for frame in range(7 * 20):
                sim.set_joints(gesture_pose(name, frame / 20))
                sim.step(1 / 20)
            for _ in range(2 * 20):
                sim.set_joints(REST)
                sim.step(1 / 20)
            joints = ["HipPitch", "KneePitch", "HipRoll"]
            actual = sim.pepper.getAnglesPosition(joints)
            assert actual == pytest.approx([REST[j] for j in joints], abs=0.08), name
    finally:
        sim.close()
