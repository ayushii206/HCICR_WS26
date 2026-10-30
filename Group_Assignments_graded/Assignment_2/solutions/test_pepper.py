
import time
from qibullet import SimulationManager

def main():
    """Launch a simple Pepper simulation."""
    simulation_manager = SimulationManager()
    client = simulation_manager.launchSimulation(gui=True)

    try:
        # Spawn Pepper and a ground plane
        pepper = simulation_manager.spawnPepper(
            client,
            spawn_ground_plane=True
        )

        print("Pepper successfully spawned!")
        print("Simulation window should be visible.")

        # Set Pepper to its initial standing posture
        pepper.goToPosture("StandInit", 0.6)

        # Keep the simulation open for inspection
        input("Press Enter to close the simulation...")

    finally:
        simulation_manager.stopSimulation(client)

if __name__ == "__main__":
    main()


