"""Actuator side: the simulated Pepper (qiBullet) and a no-simulator stand-in."""
import numpy as np

PHYSICS_HZ = 60  # enough for gesture playback, and leaves time for perception


class NullRobot:
    """Used for tests and on machines without qiBullet."""

    def __init__(self):
        self.joints = {}

    def set_joints(self, targets):
        self.joints.update(targets)

    def step(self, dt):
        pass

    def render(self, width, height):
        return np.full((height, width, 3), 60, dtype=np.uint8)

    def close(self):
        pass


class PepperSim:
    def __init__(self, gui=True):
        import pybullet
        from qibullet import SimulationManager

        self.p = pybullet
        self.gui = gui
        self.manager = SimulationManager()
        self.client = self.manager.launchSimulation(gui=gui, auto_step=False)
        if gui:
            pybullet.configureDebugVisualizer(pybullet.COV_ENABLE_GUI, 0, physicsClientId=self.client)
            pybullet.resetDebugVisualizerCamera(2.4, 90, -12, [0, 0, 0.8], physicsClientId=self.client)
        self.pepper = self.manager.spawnPepper(self.client, spawn_ground_plane=True)
        pybullet.setTimeStep(1.0 / PHYSICS_HZ, physicsClientId=self.client)
        self._build_museum()
        self._remainder = 0.0

    def set_joints(self, targets):
        names = list(targets)
        self.pepper.setAngles(names, [float(targets[n]) for n in names], 0.5)

    def step(self, dt):
        self._remainder += dt * PHYSICS_HZ
        for _ in range(int(self._remainder)):
            self.manager.stepSimulation(self.client)
        self._remainder %= 1.0

    def render(self, width, height):
        p = self.p
        view = p.computeViewMatrix([2.35, -0.25, 1.15], [0.0, 0.0, 0.78], [0, 0, 1])
        projection = p.computeProjectionMatrixFOV(42, width / height, 0.1, 20)
        renderer = p.ER_BULLET_HARDWARE_OPENGL if self.gui else p.ER_TINY_RENDERER
        image = p.getCameraImage(width, height, view, projection, shadow=1,
                                 lightDirection=[2, 1, 3], renderer=renderer,
                                 flags=p.ER_NO_SEGMENTATION_MASK, physicsClientId=self.client)
        return np.reshape(np.asarray(image[2], dtype=np.uint8), (height, width, 4))[:, :, :3]

    def close(self):
        self.manager.stopSimulation(self.client)

    # a few static props so that the scene reads as an exhibition room
    def _box(self, half, position, color):
        visual = self.p.createVisualShape(self.p.GEOM_BOX, halfExtents=half,
                                          rgbaColor=color, physicsClientId=self.client)
        self.p.createMultiBody(0, -1, visual, position, physicsClientId=self.client)

    def _build_museum(self):
        wall, wood, gold = [1.0, 0.95, 0.86, 1], [0.42, 0.30, 0.22, 1], [0.80, 0.62, 0.25, 1]
        for body in range(self.p.getNumBodies(physicsClientId=self.client)):
            if self.p.getBodyInfo(body, physicsClientId=self.client)[1] == b"ground_plane":
                self.p.changeVisualShape(body, -1, textureUniqueId=-1, rgbaColor=[0.66, 0.54, 0.42, 1],
                                         physicsClientId=self.client)
        self._box([0.05, 3.0, 1.4], [-1.9, 0, 1.4], wall)
        # technology: relay cabinet
        self._box([0.18, 0.28, 0.20], [-1.4, -1.2, 0.20], wood)
        self._box([0.12, 0.24, 0.22], [-1.4, -1.2, 0.62], [0.25, 0.27, 0.30, 1])
        for row in range(3):
            for column in range(4):
                self._box([0.01, 0.025, 0.025],
                          [-1.27, -1.35 + 0.10 * column, 0.50 + 0.11 * row], gold)
        # art: framed night sky
        self._box([0.02, 0.45, 0.36], [-1.83, -0.55, 1.45], gold)
        self._box([0.02, 0.39, 0.30], [-1.81, -0.55, 1.45], [0.10, 0.18, 0.45, 1])
        for dy, dz in [(-0.24, 0.16), (0.02, 0.20), (0.22, 0.08), (-0.08, 0.02)]:
            self._box([0.02, 0.04, 0.04], [-1.79, -0.55 + dy, 1.45 + dz], [0.98, 0.86, 0.30, 1])
        # history: inscribed stone on a plinth
        self._box([0.18, 0.28, 0.20], [-1.4, 0.9, 0.20], wood)
        self._box([0.07, 0.22, 0.30], [-1.4, 0.9, 0.70], [0.22, 0.22, 0.24, 1])
        for row in range(5):
            self._box([0.005, 0.17, 0.012], [-1.32, 0.9, 0.52 + 0.09 * row], [0.60, 0.60, 0.61, 1])
