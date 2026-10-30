"""
HCICR Assignment 2
Pepper multimodal greeting demonstration.
"""

import time
import pybullet

from qibullet import SimulationManager
from behavior_realizer import BehaviorRealizer


def main():
    """Launch Pepper and execute the multimodal greeting."""
    manager = SimulationManager()
    client = manager.launchSimulation(gui=True)

    try:
        pepper = manager.spawnPepper(
            client,
            spawn_ground_plane=True
        )

        # Original camera view from Assignment 1
        pybullet.resetDebugVisualizerCamera(
            cameraDistance=1.8,
            cameraYaw=45,
            cameraPitch=-15,
            cameraTargetPosition=[0, 0, 0.9],
            physicsClientId=client
        )

        # Begin in the default standing posture.
        pepper.goToPosture("StandInit", 0.6)
        time.sleep(2)
        
        # Record the initial joint angles for reset verification.
        joints = [
            "HeadPitch",
            "RShoulderPitch",
            "RShoulderRoll",
            "RElbowRoll",
            "RWristYaw",
            "LShoulderPitch"
        ]

        initial_angles = {
            joint: pepper.getAnglesPosition(joint)
            for joint in joints
        }

        print("Starting multimodal greeting...")
        realizer = BehaviorRealizer(pepper)
        realizer.run()
        
        # Inspect Pepper's final base pose after the BML sequence.
        body_id = pepper.getRobotModel()
        position, orientation = pybullet.getBasePositionAndOrientation(
            body_id, physicsClientId=client
        )

        print("Final Pepper position:", position)
        print(
            "Final Pepper orientation (radians):",
            pybullet.getEulerFromQuaternion(orientation)
        )

        # Restore default posture after all behaviours.
        print("Resetting Pepper...")
        pepper.goToPosture("StandInit", 0.6)
        time.sleep(3)
        
        print("\nRESET VERIFICATION")

        for joint in joints:
            initial = initial_angles[joint]
            final = pepper.getAnglesPosition(joint)
            difference = abs(final - initial)

            print(
                f"{joint:18s} "
                f"Initial: {initial:+.4f}  "
                f"Final: {final:+.4f}  "
                f"Difference: {difference:.4f} rad"
            )
        
        for joint in [
            "HeadPitch",
            "RShoulderPitch",
            "RShoulderRoll",
            "RElbowRoll",
            "RWristYaw",
            "LShoulderPitch"
        ]:
            print(joint, pepper.getAnglesPosition(joint))

        print("Greeting complete!")
        input("Press Enter to close the simulation...")

    finally:
        manager.stopSimulation(client)


if __name__ == "__main__":
    main()
