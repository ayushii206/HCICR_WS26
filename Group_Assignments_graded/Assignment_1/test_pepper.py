
import time
from qibullet import SimulationManager

# Create and launch a simulation with a graphical window.
simulation_manager = SimulationManager()
client = simulation_manager.launchSimulation(gui=True)

# Load the Pepper robot onto the ground.
pepper = simulation_manager.spawnPepper(
    client,
    spawn_ground_plane=True
)

# Move Pepper into its initial standing posture.
pepper.goToPosture("StandInit", 0.6)

print("Pepper is now standing in the simulator!")

# Keep the simulation open for 30 seconds.
time.sleep(30)

# Close the simulation.
simulation_manager.stopSimulation(client)


