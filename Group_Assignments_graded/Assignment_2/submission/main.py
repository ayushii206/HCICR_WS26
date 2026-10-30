
"""
HCICR Assignment 2
Pepper multimodal greeting demonstration.
"""

import time
import pybullet

from qibullet import SimulationManager
from behavior_realizer import BehaviorRealizer


def main():
    
    """Launch Pepper and execute the BML controlled greeting."""

    manager = SimulationManager()
    client = manager.launchSimulation(gui=True)

    try:
        # Spawn Pepper in the simulation.
        pepper = manager.spawnPepper(
            client,
            spawn_ground_plane=True
        )

        # Move Pepper into its default standing posture.
        pepper.goToPosture("StandInit", 0.6)
        time.sleep(2)

        # Set the camera before starting any greeting behaviour.
        pybullet.resetDebugVisualizerCamera(
            cameraDistance=1.8,
            cameraYaw=45,
            cameraPitch=-15,
            cameraTargetPosition=[0, 0, 0.9],
            physicsClientId=client
        )

        # Allow the camera and simulation to settle.
        # This delay is outside the BML behaviour timeline.
        print("Camera ready. Greeting begins in 8 seconds...")
        time.sleep(4)

        # Record initial joint angles for reset verification.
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

        # Execute the multimodal greeting from the BML specification.
        print("Starting multimodal greeting...")
        realizer = BehaviorRealizer(pepper)
        realizer.run()

        # Inspect Pepper's base pose after the happy swirl.
        body_id = pepper.getRobotModel()

        position, orientation = (
            pybullet.getBasePositionAndOrientation(
                body_id,
                physicsClientId=client
            )
        )

        print("Final Pepper position:", position)
        print(
            "Final Pepper orientation (radians):",
            pybullet.getEulerFromQuaternion(orientation)
        )

        # Restore Pepper's default standing posture.
        print("Resetting Pepper...")
        pepper.goToPosture("StandInit", 0.6)
        time.sleep(3)

        # Verify that the joints returned to their initial angles.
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

        print("\nGreeting complete!")
        input("Press Enter to close the simulation...")

    finally:
        # Close the simulation safely.
        manager.stopSimulation(client)


if __name__ == "__main__":
    main()
