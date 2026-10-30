import time
from qibullet import SimulationManager


def main():
    """Test Pepper's head movement for gazing at a human."""

    simulation_manager = SimulationManager()
    client = simulation_manager.launchSimulation(gui=True)

    try:
        pepper = simulation_manager.spawnPepper(
            client,
            spawn_ground_plane=True
        )

        pepper.goToPosture("StandInit", 0.6)
        time.sleep(2)

        # Raise Pepper's head to simulate looking at a human.
        print("Pepper looking at human...")
        pepper.setAngles("HeadPitch", -0.25, 0.3)
        time.sleep(4)

        # Return head to neutral.
        print("Returning head to neutral...")
        pepper.setAngles("HeadPitch", 0.0, 0.3)
        time.sleep(2)

        input("Press Enter to close the simulation...")

    finally:
        simulation_manager.stopSimulation(client)


if __name__ == "__main__":
    main()
