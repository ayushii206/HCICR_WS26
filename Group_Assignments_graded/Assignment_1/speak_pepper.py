
import pybullet
import os
import subprocess
import tempfile
import time

from gtts import gTTS
from qibullet import SimulationManager


def speak(text):
    """
    Convert the given text into speech and play it.

    Args:
        text: The sentence that Pepper should speak.
    """
    # Create a temporary MP3 file for the generated speech.
    with tempfile.NamedTemporaryFile(
        suffix=".mp3", delete=False
    ) as audio_file:
        audio_path = audio_file.name

    try:
        # Convert the text to English speech using Google TTS.
        tts = gTTS(text=text, lang="en")
        tts.save(audio_path)

        # Play the generated speech using macOS's audio player.
        subprocess.run(["afplay", audio_path], check=True)

    finally:
        # Delete the temporary file after playback.
        if os.path.exists(audio_path):
            os.remove(audio_path)


def main():
    """Launch Pepper, speak a sentence, then stop simulation."""
    simulation_manager = SimulationManager()
    client = simulation_manager.launchSimulation(gui=True)

    try:
        # Load the Pepper robot.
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

        # The text can be changed to any desired sentence.
        message = (
            "Hello everyone! I am Pepper, your friendly "
            "robot assistant. Welcome to Human Centered "
            "Interaction in Robotics!"
        )

        print("Pepper says:", message)
        speak(message)

        # Keep the robot visible after speaking.
        time.sleep(5)

    finally:
        simulation_manager.stopSimulation(client)


if __name__ == "__main__":
    main()

