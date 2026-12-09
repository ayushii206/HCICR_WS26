"""EngageBot: Pepper simulation and robot control."""

import time

import pybullet
from qibullet import SimulationManager


class PepperRobot:
    """Manage the simulated Pepper robot and its lifecycle."""

    def __init__(self):
        self.manager = SimulationManager()
        self.client = None
        self.pepper = None

    def start(self):
        """Launch the simulation and initialize Pepper."""
        self.client = self.manager.launchSimulation(gui=True)

        try:
            self.pepper = self.manager.spawnPepper(
                self.client,
                spawn_ground_plane=True
            )

            self.reset_posture()

            pybullet.resetDebugVisualizerCamera(
                cameraDistance=1.8,
                cameraYaw=45,
                cameraPitch=-15,
                cameraTargetPosition=[0, 0, 0.9],
                physicsClientId=self.client
            )

            print("[EngageBot] Pepper initialized successfully.")
        except Exception:
            self.close()
            raise

    def reset_posture(self):
        """Restore Pepper's default standing posture."""
        self.pepper.goToPosture("StandInit", 0.6)
        time.sleep(2)

    def set_joints(self, angles, speed=0.6):
        """Control robot joints from the main thread."""
        for joint, angle in angles.items():
            self.pepper.setAngles(joint, angle, speed)

    def close(self):
        """Safely stop the simulation."""
        if self.client is not None:
            self.manager.stopSimulation(self.client)
            self.client = None
            self.pepper = None
            print("[EngageBot] Simulation closed.")


if __name__ == "__main__":
    robot = PepperRobot()

    try:
        robot.start()
        print("EngageBot: Every visitor, a unique experience.")
        input("Press Enter to close the simulation...")
    finally:
        robot.close()
