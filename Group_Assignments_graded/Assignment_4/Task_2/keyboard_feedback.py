# Interactive TAMER training for Mountain Car
# w = reward (+1), a = punish (-1), esc = stop
#
# based on https://github.com/ritwikc07/hill_climb_tamer (agpl v3)
# original code copyright 2024 michał stolarz and ritwik sinha

import time
from collections import deque
from pathlib import Path

import gymnasium as gym
import numpy as np
import pygame
from sklearn import pipeline, preprocessing
from sklearn.kernel_approximation import RBFSampler
from sklearn.linear_model import SGDRegressor

FOLDER = Path(__file__).parent
ACTIONS = {0: 'left', 1: 'none', 2: 'right'}
EPISODES = 2
STEP_TIME = 0.15              # Time per training step (s)
REACTION_WINDOW = (0.2, 0.6)  # Human reaction-time window (s)


def read_feedback():
    """Read keyboard feedback and stop events."""
    reward, stop = 0, False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            stop = True
        elif event.type == pygame.KEYDOWN:
            # Accept feedback regardless of capitalization.
            if event.key == pygame.K_w:
                reward = 1
            elif event.key == pygame.K_a:
                reward = -1
            elif event.key == pygame.K_ESCAPE:
                stop = True
    return reward, stop


class Window:
    """Training interface and environment visualization."""

    def __init__(self, env):
        """Initialize the Pygame interface."""
        pygame.init()
        self.env = env
        self.screen = pygame.display.set_mode((600, 600))
        pygame.display.set_caption('Control Interface')
        self.big = pygame.font.Font('freesansbold.ttf', 60)
        self.small = pygame.font.Font('freesansbold.ttf', 18)
        self.flash = (0, 0.0)  # Feedback value and display expiry

    def text(self, font, words, pos, colour=(255, 255, 255)):
        """Render centered text."""
        img = font.render(words, True, colour)
        self.screen.blit(img, img.get_rect(center=pos))

    def panel(self, title, status=''):
        """Display the current action and training status."""
        self.screen.fill((128, 128, 128), (0, 0, 600, 200))
        self.text(self.small, 'W: reward    A: punish    Esc: stop', (300, 20))
        self.text(self.big, title, (300, 90))
        reward, until = self.flash
        if time.time() < until:
            colour = (0, 160, 0) if reward > 0 else (200, 0, 0)
            self.text(self.big, f'{reward:+d}', (510, 90), colour)
        self.text(self.small, status, (300, 170))
        pygame.display.update()

    def car(self):
        """Render the Mountain Car environment."""
        frame = np.moveaxis(self.env.render(), 0, 1)
        self.screen.blit(pygame.surfarray.make_surface(frame), (0, 200))
        pygame.display.update()

    def wait_for_space(self, status):
        """Wait for training to start; return True if cancelled."""
        self.car()
        self.panel('Press SPACE', status)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return True
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return False
                    if event.key == pygame.K_ESCAPE:
                        return True
            time.sleep(0.05)


class HumanModel:
    """Human reinforcement model with one regressor per action."""

    def __init__(self, env):
        """Initialize RBF features and action-specific regressors."""
        samples = np.array([env.observation_space.sample() for _ in range(10000)],
                           dtype='float64')
        self.scaler = preprocessing.StandardScaler().fit(samples)
        self.rbf = pipeline.FeatureUnion(
            [(f'rbf{i}', RBFSampler(gamma=gamma, n_components=100))
             for i, gamma in enumerate((5.0, 2.0, 1.0, 0.5))])
        self.rbf.fit(self.scaler.transform(samples))

        start = self.features(env.reset()[0])
        self.models = []
        for _ in ACTIONS:
            model = SGDRegressor(learning_rate='constant')
            model.partial_fit([start], [0])
            self.models.append(model)

    def features(self, state):
        """Transform the state into RBF features."""
        return self.rbf.transform(self.scaler.transform([state]))[0]

    def best_action(self, state):
        """Select the action with the highest predicted reinforcement."""
        f = self.features(state)
        return int(np.argmax([m.predict([f])[0] for m in self.models]))

    def learn(self, state, action, reward):
        """Update the model using feedback for the current action."""
        self.models[action].partial_fit([self.features(state)], [reward])

    def learn_with_credit(self, history, pressed_at, reward):
        """Distribute feedback across recent state-action pairs."""
        low, high = REACTION_WINDOW
        recent = [(self.features(s), a) for s, t, a in history
                  if low < pressed_at - t < high]
        if not recent:
            return
        share = 1 / len(recent)
        error = reward - sum(share * self.models[a].predict([f])[0] for f, a in recent)
        for f, a in recent:
            # Update the regressor associated with the credited action.
            model = self.models[a]
            model.coef_ += model.eta0 * error * share * f
            model.intercept_ += model.eta0 * error * share


def run_trained(model, env, window=None):
    """Evaluate the trained policy without human feedback."""
    state = env.reset()[0]
    total, done, timeout = 0, False, False
    while not (done or timeout):
        action = model.best_action(state)
        state, r, done, timeout, _ = env.step(action)
        total += r
        read_feedback()  # Process pending Pygame events.
        if window:
            window.car()
            window.panel(ACTIONS[action], 'trained agent, no feedback')
            time.sleep(0.05)
    return total


def train(credit_assignment):
    """Train and evaluate TAMER with the selected credit assignment mode."""
    name = 'ca_true' if credit_assignment else 'ca_false'
    screenshot = str(FOLDER / f'screenshot_{name}.png')
    env = gym.make('MountainCar-v0', render_mode='rgb_array')
    env.reset()
    model = HumanModel(env)
    window = Window(env)
    history = deque(maxlen=30)  # (state, time, action)
    best = -np.inf
    rewards = punishments = step = episode = 0
    steps_taken = []
    reached_goal = False

    def status():
        """Format the current training statistics."""
        return (f'episode {episode + 1} | step {step} | furthest x {best:.2f} '
                f'(goal 0.50) | +{rewards} -{punishments}')

    stop = window.wait_for_space(f'credit assignment: {credit_assignment}')

    for episode in range(EPISODES):
        if stop:
            break
        state = env.reset()[0]
        history.clear()  # Prevent credit assignment across episodes.
        done = False
        step = 0

        while not done and not stop:
            window.car()
            action = model.best_action(state)
            history.append((state, time.time(), action))
            new_best = state[0] > best
            best = max(best, float(state[0]))
            window.panel(ACTIONS[action], status())
            if new_best:
                pygame.image.save(window.screen, screenshot)
            next_state, _, done, _, _ = env.step(action)
            step += 1

            # Collect human feedback during the training step.
            end = time.time() + STEP_TIME
            answered = False
            while time.time() < end:
                time.sleep(0.01)
                reward, quit_pressed = read_feedback()
                stop = stop or quit_pressed
                if reward and not answered:
                    answered = True
                    if credit_assignment:
                        model.learn_with_credit(history, time.time(), reward)
                    else:
                        model.learn(state, action, reward)
                    rewards += reward > 0
                    punishments += reward < 0
                    window.flash = (reward, time.time() + 0.4)
                window.panel(ACTIONS[action], status())
            state = next_state

        steps_taken.append(step)
        if done:
            reached_goal = True
            best = max(best, float(state[0]))
            window.car()
            window.panel('GOAL!', status())
            pygame.image.save(window.screen, screenshot)

    if steps_taken:
        run_trained(model, env, window)
        window.panel('Evaluating')
        score = np.mean([run_trained(model, env) for _ in range(30)])
        summary = (f'credit assignment: {credit_assignment}\n'
                   f'reached goal: {reached_goal}\n'
                   f'furthest position: {best:.2f} (goal 0.50)\n'
                   f'steps per episode: {steps_taken}\n'
                   f'rewards / punishments: {rewards} / {punishments}\n'
                   f'average score over 30 test runs: {score:.1f}\n')
        print(summary)
        (FOLDER / f'results_{name}.txt').write_text(summary)

    env.close()
    pygame.quit()


if __name__ == '__main__':
    train(credit_assignment=False)
