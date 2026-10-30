import pybullet
import time
import threading

from qibullet import SimulationManager
from wave_pepper import wave
from speak_pepper import speak


def main():
    """Start the simulator and make Pepper wave while speaking."""
    simulation_manager = SimulationManager()
    client = simulation_manager.launchSimulation(gui=True)

    try:
        # Create Pepper and move it into its initial posture.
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

        message = (
            "Hello everyone! My name is Pepper. "
            "Welcome to Human Centered Interaction in Robotics. "
            "It is nice to meet you!"
        )

        # Generate and play speech in a separate thread so the
        # robot can move its arm while the audio is playing.
        speech_thread = threading.Thread(
            target=speak, args=(message,)
        )
        speech_thread.start()

        # Perform the waving gesture in the main thread.
        wave(pepper, repetitions=3)

        # Wait for the speech to finish before closing.
        speech_thread.join()
        time.sleep(3)

    finally:
        simulation_manager.stopSimulation(client)


if __name__ == "__main__":
    main()

