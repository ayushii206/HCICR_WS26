import pybullet
import time
from qibullet import SimulationManager


def wave(pepper, repetitions=3):
    """
    Make Pepper wave its right arm.

    Args:
        pepper: Pepper robot instance in qiBullet.
        repetitions: Number of waving movements.
    """
    # Raise the right arm and bend the elbow.
    pepper.setAngles("RShoulderPitch", -0.5, 0.5)
    pepper.setAngles("RShoulderRoll", -0.3, 0.5)
    pepper.setAngles("RElbowRoll", 1.0, 0.5)
    time.sleep(2)

    # Move the elbow repeatedly to perform the wave.
    for _ in range(repetitions):
        pepper.setAngles("RElbowRoll", 0.4, 0.5)
        time.sleep(0.8)

        pepper.setAngles("RElbowRoll", 1.0, 0.5)
        time.sleep(0.8)

    # Return to the initial standing posture.
    pepper.goToPosture("StandInit", 0.5)
    time.sleep(2)


def main():
    """Launch Pepper, perform the wave, and close the simulation."""
    simulation_manager = SimulationManager()
    client = simulation_manager.launchSimulation(gui=True)

    try:
        # Spawn Pepper on the ground.
        pepper = simulation_manager.spawnPepper(
            client, spawn_ground_plane=True
        )
	# Adjust the camera to clearly show Pepper's gestures.
        pybullet.resetDebugVisualizerCamera(
            cameraDistance=1.8,
            cameraYaw=45,
            cameraPitch=-15,
            cameraTargetPosition=[0, 0, 0.9],
            physicsClientId=client
        )

        pepper.goToPosture("StandInit", 0.6)
        time.sleep(2)

        # Perform the waving gesture.
        wave(pepper, repetitions=3)

        # Keep the window open briefly after waving.
        time.sleep(5)

    finally:
        simulation_manager.stopSimulation(client)


if __name__ == "__main__":
    main()


