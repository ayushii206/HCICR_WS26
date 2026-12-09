# EngageBot

## An Adaptive Social Robot for Personalized Museum Experiences

**Every visitor, a unique experience.**

### Project Information

- **Course:** Human-Centered Interaction and Collaboration in Robotics (HCICR)
- **Institution:** Hochschule Bonn-Rhein-Sieg
- **Semester:** Winter Semester 2026/27
- **Checkpoint 2:** 10 December 2026
- **Final demonstration:** 21 January 2027

### Team

- Ayushi Arora
- Hari Mohan
- Saloni Pathak

---

## 1. Project Overview

EngageBot is an adaptive social robot designed to provide
personalized museum experiences through human-robot interaction.

Traditional museum guides often provide predefined explanations
that do not account for individual visitor preferences or
engagement levels.

EngageBot addresses this problem by combining visitor perception,
conversational preference collection, probabilistic decision-making
and multimodal robot behavior.

The system uses a simulated Pepper robot to recommend suitable
museum exhibits and adapt its explanations according to estimated
visitor engagement.

This branch preserves the independent OpenCV-based modular
implementation developed for Checkpoint 2.

## 2. Implemented Features

- Pepper simulation using qiBullet and PyBullet.
- Real-time webcam-based frontal face detection.
- Time-based visitor presence confirmation.
- Independent temporary face-loss handling component.
- Automatic greeting following visitor confirmation.
- Keyword-based conversational preference collection.
- Input validation and basic abusive language filtering.
- Dynamic macOS text-to-speech.
- Coordinated waving, nodding and illustrative arm gestures.
- Bayesian exhibit recommendation.
- Bayesian engagement estimation and adaptive behavior selection.
- Missing-evidence handling in engagement inference.
- Object-oriented interaction controller.
- Complete greeting-to-farewell interaction.
- Controlled engagement demonstration modes.

## 3. Software Architecture

The implementation follows a modular, object-oriented design.
Independent components are coordinated through a central
interaction controller.

```mermaid
flowchart TD
    V[Visitor] --> P[Visitor Perception]
    V --> D[Dialogue Manager]
    P --> F[Face Detector]
    P --> T[Presence Tracker]
    D --> L[Language Filter]
    P --> C[Interaction Controller]
    D --> C
    C <--> A[Bayesian Network A]
    C <--> B[Bayesian Network B]
    C --> M[Multimodal Behavior]
    M --> S[macOS Text-to-Speech]
    M --> R[Pepper Robot]
    R --> Q[qiBullet / PyBullet]
```

### Interaction State Machine

```mermaid
flowchart TD
    W[WAITING] --> G[GREETING]
    W --> X[ABORTED]
    G --> P[PREFERENCES]
    P --> R[RECOMMENDING]
    R --> E[EXPLAINING]
    E --> A[ADAPTING]
    A --> C[Continue]
    A --> Q[Ask Question]
    A --> S[Shorten Explanation]
    C --> F[FAREWELL]
    Q --> F
    S --> F
    F --> Z[COMPLETE]
```

### Module Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Application entry point, visitor detection and engagement observation |
| `src/pepper_robot.py` | Simulation initialization, robot joint control and shutdown |
| `src/face_detection.py` | OpenCV frontal face detection |
| `src/presence_tracker.py` | Time-based visitor presence stabilization |
| `src/multimodal_behavior.py` | Speech and gesture coordination |
| `src/dialogue_manager.py` | Conversational preference collection |
| `src/language_filter.py` | Basic abusive language filtering |
| `src/recommendation_bn.py` | Bayesian exhibit recommendation |
| `src/engagement_bn.py` | Bayesian engagement and behavior inference |
| `src/interaction_controller.py` | Interaction state machine |
| `tests/test_integration.py` | Controlled automated integration tests |
| `requirements.txt` | Pinned direct Python dependencies |

## 4. Visitor Perception

The system uses OpenCV Haar cascade classification to detect
frontal faces from webcam frames.

When multiple faces are detected, the largest detected face
is selected as the primary visitor.

The independent presence tracker applies temporal filtering
to reduce the effects of intermittent detection failures.

| Parameter | Value |
|---|---|
| Visitor confirmation threshold | 0.5 seconds |
| Temporary face-loss tolerance | 2 seconds |
| Engagement response window | 20 seconds |
| Minimum engagement observation | 3 seconds |
| Frontal face ratio threshold | 60% |
| Long interaction threshold | 60 seconds |

The presence tracker maintains confirmed visitor presence
during short detection failures.

In the integrated application, webcam perception is performed
during visitor acquisition and engagement observation, rather
than continuously throughout the conversation.

Frontal face visibility is used as an approximate orientation
cue. It is not a direct measurement of eye gaze.

## 5. Bayesian Network A: Exhibit Recommendation

The first Bayesian network recommends an exhibit based on
three visitor preferences.

### Network Structure

```mermaid
flowchart TD
    I[Visitor Interest] --> E[Recommended Exhibit]
    T[Available Time] --> E
    P[Explanation Preference] --> E
```

| Variable | Possible states |
|---|---|
| Visitor interest | Technology, Art, History |
| Available time | Short, Long |
| Explanation preference | Brief, Detailed |
| Recommended exhibit | Technology, Art, History |

The network contains four nodes, three directed edges and
twelve conditional probability distributions for the
recommendation variable.

### Probability Model

The initial conditional probability tables are generated
using normalized heuristic weights.

- Matching visitor interest: weight multiplier of 6.
- Matching available time: weight multiplier of 1.5.
- Matching explanation preference: weight multiplier of 1.5.

The recommendation is selected using the highest posterior
probability.

### Example Verified Result

For a visitor interested in technology, with sufficient time
and a preference for detailed explanations:

| Exhibit | Posterior probability |
|---|---:|
| Technology | 80.60% |
| Art | 5.97% |
| History | 13.43% |

Selected recommendation: **Technology**.

The current weighting scheme prioritizes the stated interest.
Secondary preferences influence posterior probabilities but
do not override the primary interest for complete evidence.

## 6. Bayesian Network B: Engagement-Aware Adaptation

The second Bayesian network estimates visitor engagement
from uncertain observations and selects an adaptive behavior.

### Network Structure

```mermaid
flowchart TD
    G[Gaze Direction] --> E[Engagement Level]
    R[Response Behavior] --> E
    T[Interaction Duration] --> E
    E --> B[Adaptive Behavior]
```

| Variable | Possible states |
|---|---|
| Gaze direction | Toward Robot, Away |
| Response behavior | Responsive, Unresponsive |
| Interaction duration | Short, Long |
| Engagement level | High, Medium, Low |
| Adaptive behavior | Continue, Ask Question, Shorten Explanation |

The network contains five nodes and four directed edges.

Engagement is an intermediate latent variable. The final
behavior probabilities are obtained by marginalizing over
the possible engagement levels.

Both Bayesian networks use pyAgrum's LazyPropagation
inference algorithm.

### Live Engagement Evidence

- Frontal face detection in at least 60% of observation frames
  supplies an approximate Toward Robot orientation cue.
- Insufficient frontal face visibility results in unknown
  gaze evidence rather than a definite Away classification.
- A nonempty, non-abusive response within the observation
  window is classified as Responsive.
- Interaction duration is measured from the beginning of
  the visitor session.

### Verified Controlled Scenarios

| Gaze | Response | Duration | Selected behavior |
|---|---|---|---|
| Toward Robot | Responsive | Long | Continue |
| Toward Robot | Unresponsive | Short | Ask Question |
| Away | Unresponsive | Short | Shorten Explanation |

Missing evidence can be marginalized by the inference engine.

The conditional probability tables are assumption-based and
have not been learned from empirical visitor observations.

## 7. Multimodal Robot Behavior

The simulated Pepper robot communicates using dynamic speech
and coordinated joint movements.

Implemented social gestures include:

- Waving during greeting and farewell.
- Head nodding during acknowledgment.
- Illustrative arm movements during exhibit explanations.

Speech is generated using the macOS `say` command.

Speech playback runs asynchronously while robot motion
commands remain on the main simulation thread to avoid
previously observed native simulation instability.

## 8. Installation

### Tested Environment

| Dependency | Version |
|---|---|
| Platform | Intel-based macOS |
| Python | 3.10.22 |
| NumPy | 2.2.6 |
| PyBullet | 3.2.7 |
| qiBullet | 1.4.6 |
| OpenCV package | 4.12.0.88 |
| pyAgrum | 2.2.1 |

The application also requires:

- A functioning webcam.
- Camera permission for the terminal application.
- The macOS `say` command.
- qiBullet Pepper robot resources.

### Clone This Implementation

```bash
git clone --branch engagebot-opencv-modular --single-branch https://github.com/ayushii206/HCICR_WS26.git
cd HCICR_WS26/Project/EngageBot
```

### Create a Python Environment

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

The existing course-level virtual environment can also be used
if the required dependencies are already installed.

qiBullet may require robot resources to be installed during
the first simulation launch.

If the webcam cannot be accessed, enable camera permissions
under macOS System Settings, Privacy & Security, Camera.

## 9. Running EngageBot

From the EngageBot project directory, with the appropriate
Python environment activated:

```bash
python main.py
```

### Interaction Instructions

1. Look toward the webcam until visitor presence is confirmed.
2. Pepper automatically initiates the greeting.
3. Answer the preference questions in the terminal.
4. Observe the Bayesian recommendation and exhibit explanation.
5. During engagement observation, return focus to the terminal.
6. Enter a response within the displayed 20-second window.
7. Observe the selected adaptive behavior.
8. Complete the interaction and farewell.

### Example Visitor Responses

- I am interested in robotics.
- I prefer a detailed explanation.
- I have plenty of time.
- Yes, that sounds interesting.

## 10. Controlled Demonstration Modes

The application provides three controlled engagement scenarios.

```bash
python main.py --engagement-demo high
python main.py --engagement-demo medium
python main.py --engagement-demo low
```

| Mode | Expected adaptive behavior |
|---|---|
| high | Continue |
| medium | Ask Question |
| low | Shorten Explanation |

These modes supply predefined engagement evidence instead of
automatically measuring engagement observations.

Initial webcam visitor detection and simulated Pepper behavior
remain active.

Controlled scenarios must not be interpreted as independently
measured human engagement.

## 11. Individual Component Demonstrations

Each major component can be executed independently.

```bash
python src/pepper_robot.py
python src/face_detection.py
python src/presence_tracker.py
python src/multimodal_behavior.py
python src/dialogue_manager.py
python src/recommendation_bn.py
python src/engagement_bn.py
```

Press Q in the camera window to exit the independent webcam
demonstrations.

The Bayesian network modules print their network structures,
conditional probability tables and scenario test results.

## 12. Testing and Verification

### Automated Integration Tests

```bash
python tests/test_integration.py
```

The integration tests use mock robot behaviors and controlled
visitor evidence.

They verify three complete interaction scenarios and an
interaction-abort scenario when no visitor is present.

### Bayesian Network Tests

```bash
python src/recommendation_bn.py
python src/engagement_bn.py
```

### Verified Development Results

| Test | Result |
|---|---|
| Python dependency imports | Passed |
| Dependency consistency check | Passed |
| Pepper initialization and shutdown | Passed |
| Live webcam face detection | Passed |
| Presence tracking timing scenarios | 10/10 passed |
| Multimodal behavior execution | Completed successfully |
| Preference collection and input filtering | Passed |
| Network A recommendation scenarios | 12/12 passed |
| Network A secondary evidence-influence tests | 2/2 passed |
| Network B engagement scenarios | 8/8 passed |
| Network B evidence-influence tests | 3/3 passed |
| Network B missing-evidence test | Passed |
| Controlled integration tests | 4/4 passed |
| Live greeting-to-farewell interaction | Completed |
| Refined live response capture | Passed in focused retest |

The presence tracking timing tests and focused response capture
test were performed during development using standalone test
commands. They are not currently included in the dedicated
automated integration test file.

### Live Interaction Verification

A complete live interaction was executed using the webcam,
simulated Pepper robot, typed visitor dialogue and both
Bayesian networks.

An initial response-capture issue was identified during
engagement observation.

The response window was subsequently increased from 10 to
20 seconds, and timing was adjusted to begin after camera
initialization.

The focused retest successfully captured a visitor response
after 4.7 seconds and classified the visitor as Responsive.

A complete end-to-end live retest following this refinement
remains pending.

These functional tests verify implementation behavior.
They do not establish empirical recommendation accuracy
or human engagement classification accuracy.

## 13. Checkpoint 2 Documentation

The software architecture document describes the modular
implementation, interaction state machine, Bayesian networks,
verification results and current limitations.

[EngageBot - Milestone 2 Software Architecture (PDF)](milestone_2/EngageBot_Milestone2_Software_Architecture.pdf)

No independent demonstration video is currently included
in this branch.

## 14. Current Limitations

- Frontal face visibility is an orientation proxy, not actual
  eye-gaze tracking.
- Webcam monitoring is performed at selected interaction
  stages rather than continuously throughout the conversation.
- The independent presence tracker has not yet been integrated
  into continuous session recovery during dialogue.
- Visitor responses are typed rather than spoken.
- Preference extraction and language filtering are keyword-based.
- Bayesian probability tables are heuristic.
- Secondary recommendation preferences do not override the
  primary stated interest under the current weighting scheme.
- Exhibit descriptions represent illustrative museum content.
- The application handles one visitor session per execution.
- Speech synthesis is macOS-specific.
- Exact speech-motion synchronization has not been measured.
- A complete post-response-refinement live retest is pending.
- Comparative evaluation against a fixed-script guide remains
  pending.

## 15. Planned Improvements

- Continuous visitor perception and session recovery.
- Improved head orientation and engagement observations.
- More flexible conversational input handling.
- More diverse exhibit alternatives.
- Cross-platform speech synthesis.
- Automatic management of subsequent visitor sessions.
- Expanded automated regression tests.
- Comparative evaluation against a fixed-script museum guide.
- Further robustness and human-interaction testing.

## 16. Repository Organization

This repository preserves two independent technical
implementations of EngageBot.

| Branch | Purpose |
|---|---|
| `main` | Existing HCICR coursework |
| `engagebot-opencv-modular` | OpenCV-based modular implementation |
| `engagebot-dashboard-mediapipe` | Dashboard-based MediaPipe implementation |

[Dashboard-based implementation](https://github.com/ayushii206/HCICR_WS26/tree/engagebot-dashboard-mediapipe/Project/EngageBot)

The implementations are maintained separately for technical
comparison, reproducibility and preservation of development work.

A combined final implementation will be considered following
group discussion and agreement.

No integration or merge between the implementations has
been performed.

## 17. Development Attribution

The Pepper initialization, waving and nodding implementations
adapt previous HCICR group assignment work.

This implementation extends those components with visitor
perception, dynamic museum dialogue, probabilistic inference,
adaptive explanations and an object-oriented interaction
controller.
