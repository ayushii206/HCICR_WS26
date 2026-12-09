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

- Simulated Pepper robot using qiBullet and PyBullet.
- Real-time OpenCV frontal face detection.
- Time-based visitor presence confirmation.
- Independent temporary face-loss handling component.
- Automatic multimodal greeting.
- Keyboard-based visitor dialogue.
- Optional offline speech recognition using Vosk.
- Sequential keyboard fallback when speech is unavailable.
- Keyword-based preference extraction and input validation.
- Basic abusive language filtering.
- Dynamic macOS text-to-speech.
- Coordinated waving, nodding and illustrative arm gestures.
- Bayesian recommendation across three exhibit categories.
- Six museum topics, with two topics per exhibit.
- Explicit topic acceptance and rejection.
- Alternative topic and exhibit recommendations.
- Bayesian recalculation following preference refinement.
- Prevention of repeated rejected exhibit recommendations.
- Bayesian engagement estimation and adaptive behavior selection.
- Missing-evidence handling in engagement inference.
- Visitor-requested termination and polite farewell.
- Object-oriented interaction controller.
- Controlled engagement demonstration modes.

## 3. Software Architecture

EngageBot follows a modular, object-oriented architecture.
The application entry point initializes the robot, perception,
input interface and interaction controller.

The controller coordinates preference collection, probabilistic
inference, hierarchical topic selection and multimodal behavior.

### Component Architecture

```mermaid
flowchart TD
    V[Visitor] --> CAM[Webcam]
    V --> K[Keyboard input]
    V --> MIC[Microphone]

    CAM --> F[Face Detector]
    F --> P[Visitor Perception]
    F --> T[Presence Tracker]
    T --> P

    MIC --> SI[Speech Input - Vosk]
    SI -. Keyboard fallback .-> K

    K --> D[Dialogue Manager]
    SI --> D
    K --> C[Interaction Controller]
    SI --> C

    D --> L[Language Filter]
    C --> L
    D --> C
    P --> C

    C <--> A[Bayesian Network A]
    C <--> B[Bayesian Network B]

    C --> H[Hierarchical Topic Selection]
    H --> C

    C --> M[Multimodal Behavior]
    D --> M
    M --> S[macOS Text-to-Speech]
    M --> R[Pepper Robot]
    R --> Q[qiBullet / PyBullet]

    S --> V
    R --> V
```

Hierarchical topic selection is part of the interaction controller,
not an additional independent software module or Bayesian network.

### Interaction State Machine

```mermaid
flowchart TD
    W[WAITING] -->|Visitor confirmed| G[GREETING]
    W -->|Acquisition cancelled| X[ABORTED]

    G --> P[PREFERENCES]
    P --> R[RECOMMENDING]
    R --> T[TOPIC_SELECTION]

    T -->|Accepted or unconfirmed| E[EXPLAINING]
    T -->|First topic rejected| T
    T -->|Both topics rejected| U[REFINING]
    T -->|Stop or all exhibits rejected| F[FAREWELL]

    U -->|New interest selected| R
    U -->|Declined or unconfirmed| F

    E --> A[ADAPTING]

    A --> C[Continue]
    A --> Q[Ask Question]
    A --> S[Shorten Explanation]

    C --> F
    Q --> F
    S --> F

    F --> Z[COMPLETE]
```

Topic acceptance and engagement assessment are separate stages.
A negative topic decision triggers recommendation refinement,
whereas a negative answer to an engagement question can still
represent responsive interaction.

### Module Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Application entry point, input selection and visitor perception |
| `src/pepper_robot.py` | Simulation initialization, robot joint control and shutdown |
| `src/face_detection.py` | OpenCV frontal face detection |
| `src/presence_tracker.py` | Time-based visitor presence stabilization |
| `src/multimodal_behavior.py` | Speech and gesture coordination |
| `src/dialogue_manager.py` | Conversational preference collection |
| `src/language_filter.py` | Basic abusive language filtering |
| `src/recommendation_bn.py` | Bayesian exhibit recommendation |
| `src/engagement_bn.py` | Bayesian engagement and behavior inference |
| `src/interaction_controller.py` | State machine, topic selection and preference refinement |
| `src/speech_input.py` | Offline microphone speech recognition and keyboard fallback |
| `tests/test_integration.py` | Eleven controlled automated integration tests |
| `requirements.txt` | Core Python dependencies |
| `requirements-speech.txt` | Optional speech recognition dependencies |

The final implementation contains eleven core Python files,
including the application entry point. Test files and experimental
modules are excluded from this count.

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


### Hierarchical Topic Recommendation

Network A determines the exhibit category. Topic selection within
the recommended exhibit is handled deterministically by the
interaction controller.

| Exhibit | Primary topic | Alternative topic |
|---|---|---|
| Technology | Robotics and AI | Space exploration |
| Art | Paintings | Sculptures |
| History | Ancient civilizations | Medieval history |

The recommendation process follows these rules:

1. Infer the recommended exhibit using the collected preferences.
2. Offer its primary topic.
3. If rejected, offer the alternative topic in the same exhibit.
4. If both topics are rejected, offer the remaining exhibit categories.
5. Update the visitor interest while preserving the original time
   and explanation preferences.
6. Recalculate Network A using the updated evidence.
7. Exclude previously rejected exhibits from future offers.
8. End politely if the visitor declines further recommendations.

An empty topic response is treated as unconfirmed rather than
rejected. The controller offers a short introduction and proceeds
to engagement assessment. Unconfirmed acceptance does not permit
the detailed explanation in the Continue branch.

The Bayesian network structure and conditional probability tables
are unchanged. Rejection history and topic-level selection are
managed by the interaction controller.

### Verified Live Recommendation Refinement

A live spoken interaction used History, Long and Detailed as
the initial preferences.

| Exhibit | Initial posterior | Revised posterior |
|---|---:|---:|
| Technology | 13.43% | 21.43% |
| Art | 5.97% | 57.14% |
| History | 80.60% | 21.43% |

The visitor rejected Ancient civilizations and Medieval history,
selected Art, rejected Paintings and accepted Sculptures.

Network A recalculated its probabilities after the interest changed.
The original time and explanation preferences were preserved.

These probabilities are model outputs, not empirically measured
visitor satisfaction probabilities.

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

Topic acceptance is evaluated separately from engagement.
A valid positive or negative response to the engagement question
can provide Responsive evidence.

The live application does not infer a definite Away state from
missing frontal face detection. Away evidence is available in
controlled demonstration scenarios.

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
| Vosk (optional) | 0.3.44 |
| sounddevice (optional) | 0.5.3 |

The application also requires a functioning webcam, camera
permissions, the macOS `say` command and qiBullet Pepper resources.

Speech mode additionally requires a microphone, microphone
permissions and a compatible Vosk English recognition model.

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

An existing compatible course-level virtual environment can
also be used.

qiBullet may require robot resources during its first launch.

### Optional Offline Speech Recognition

Install the additional speech dependencies:

```bash
python -m pip install -r requirements-speech.txt
python -m pip check
```

Download and extract the English recognition model:

```bash
MODEL_DIR="$HOME/.cache/engagebot/models"

mkdir -p "$MODEL_DIR"

curl -fL https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip -o "$MODEL_DIR/vosk-model-small-en-us-0.15.zip"

unzip -n "$MODEL_DIR/vosk-model-small-en-us-0.15.zip" -d "$MODEL_DIR"
```

The expected model directory is:

```text
~/.cache/engagebot/models/vosk-model-small-en-us-0.15/
```

The speech model is stored outside the Git repository.
It is not included in the submission source files.

Model source: https://alphacephei.com/vosk/models

Speech recognition runs locally after the model is installed.
No cloud speech recognition service is required.

### Permissions and Troubleshooting

In macOS System Settings, open Privacy & Security and enable
Camera and Microphone access for the terminal application.

If speech initialization fails, EngageBot continues in keyboard
mode. Keyboard-only operation does not require the Vosk model.

## 9. Running EngageBot

Activate the appropriate Python environment and run the application
from the EngageBot project directory.

### Keyboard Mode

```bash
python main.py
```

### Speech Mode

```bash
python main.py --speech
```

Speech recognition is optional. When an utterance is not captured,
the preference and topic-selection dialogue provides keyboard
fallback.

The speech recognition module loads the model once and listens
using the default microphone.

### Interaction Instructions

1. Look toward the webcam until visitor presence is confirmed.
2. Pepper automatically greets the visitor.
3. Answer the three preference questions.
4. Observe the Bayesian exhibit recommendation.
5. Accept or reject the offered topic.
6. Select an alternative exhibit if both topics are rejected.
7. Observe the topic-specific introduction.
8. Respond to the separate engagement question.
9. Observe the selected adaptive behavior.
10. Complete the interaction and farewell.

In speech mode, wait until the listening prompt appears before
speaking. In keyboard mode, type after the Visitor prompt.

During live engagement observation, the response window is
20 seconds. Speech recognition runs alongside webcam observation;
keyboard fallback becomes available if no utterance is captured.

During regular speech dialogue, keyboard fallback follows the
speech listening phase rather than running simultaneously.

### Example Interaction

| Question | Example response |
|---|---|
| Interest | History |
| Explanation preference | Detail |
| Available time | Plenty |
| Ancient civilizations | No |
| Medieval history | No |
| Technology or Art | Art |
| Paintings | No |
| Sculptures | Yes |
| Heard about this topic before | No |

This example reproduces the successfully verified spoken
hierarchical recommendation scenario.

The engagement response does not have to be positive.
Both yes and no can constitute Responsive evidence.

During topic selection or exhibit refinement, the visitor
can say or type `stop` to end the interaction politely.

Pressing Enter with an empty topic response leaves acceptance
unconfirmed. In speech mode this is available at the keyboard
fallback prompt.

## 10. Controlled Demonstration Modes

The application provides three controlled engagement scenarios.

```bash
python main.py --engagement-demo high
python main.py --engagement-demo medium
python main.py --engagement-demo low
```

Speech input can also be requested using `--speech`.

| Mode | Gaze | Response | Duration | Adaptive behavior |
|---|---|---|---|---|
| high | Toward Robot | Responsive | Long | Continue |
| medium | Away | Responsive | Short | Ask Question |
| low | Away | Unresponsive | Short | Shorten Explanation |

These modes supply predefined engagement evidence instead of
measuring engagement observations.

Initial webcam visitor detection, preference dialogue,
topic selection and simulated Pepper behavior remain active.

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

### Optional Speech Component Demonstration

```bash
python src/speech_input.py
```

This standalone demonstration exercises microphone recognition,
silence handling and keyboard fallback. It requires the optional
speech dependencies and installed Vosk model.

## 12. Testing and Verification

### Reproduce the Final Regression Suite

```bash
python src/recommendation_bn.py
python src/engagement_bn.py
python -m unittest discover -s tests -v
python -m pip check
```

### Final Automated Functional Checks

| Test category | Result |
|---|---:|
| Network A recommendation scenarios | 12/12 passed |
| Network A evidence-influence checks | 2/2 passed |
| Network B engagement scenarios | 8/8 passed |
| Network B evidence-influence checks | 3/3 passed |
| Network B missing-evidence check | 1/1 passed |
| Controlled integration tests | 11/11 passed |
| Total | 37/37 passed |

The integration tests completed in 0.089 seconds during the
final regression run on 9 December 2026.

Python syntax validation, dependency consistency and Git diff
validation also completed successfully.

### Integration Test Coverage

- High engagement: Continue.
- Medium engagement: Ask Question.
- Low engagement: Shorten Explanation.
- Visitor acquisition cancelled.
- Alternative topic selection.
- Alternative exhibit selection and Bayesian recalculation.
- Prevention of repeated rejected exhibit recommendations.
- Visitor-requested termination.
- Exhaustion of all available exhibit alternatives.
- Invalid and abusive response recovery.
- Unconfirmed topic acceptance.

Integration tests use mock robot behaviors and controlled
engagement evidence.

### Additional Component-Level Verification

| Component | Result |
|---|---|
| Pepper initialization and shutdown | Passed |
| Live webcam face detection | Passed |
| Presence tracking timing checks | 10/10 passed |
| Multimodal behavior execution | Completed successfully |
| Preference collection and input filtering | Passed |
| Focused keyboard response capture | Passed |
| Standalone speech recognition | Tested |
| Speech silence handling | Passed |
| Standalone keyboard fallback | Passed |

The presence tracking timing checks and standalone speech
tests were performed separately during development.
They are not included in the 37 automated functional checks.

The standalone speech trial included an incorrect recognition
of the word Detailed. Using Detail was successful in subsequent
live interactions.

### Live Speech-Enabled Interaction

The final spoken interaction successfully demonstrated:

- Visitor acquisition and greeting.
- Spoken preference collection.
- Rejection of both History topics.
- Selection of Art and recalculation of Network A.
- Rejection of Paintings and acceptance of Sculptures.
- Live engagement observation.
- Topic-specific detailed explanation.
- Farewell and clean simulation shutdown.

| Measured or inferred quantity | Result |
|---|---|
| Recognized spoken responses | 9 |
| Frontal face ratio during observation | 100% |
| Engagement response capture time | 3.6 seconds |
| Interaction duration at observation | 106.8 seconds |
| Estimated High engagement probability | 85.00% |
| Continue behavior probability | 74.20% |
| Selected topic | Sculptures |
| Final state | COMPLETE |

No speech retries or keyboard fallback occurred during this
particular interaction.

The result is a functional demonstration, not a statistically
validated speech recognition accuracy measurement.

### Live Keyboard Interaction

A separate final keyboard-mode interaction verified:

- Preference synonym recognition.
- Abusive language filtering and dialogue recovery.
- Rejection of Robotics and AI.
- Rejection of Space exploration.
- Alternative exhibit options.
- Visitor-requested termination.
- Farewell and clean simulation shutdown.

The final outcome was declined, with state COMPLETE.
Engagement inference was correctly skipped because no topic
was accepted or left unconfirmed.

Earlier post-refinement live keyboard tests also verified
successful engagement response capture and both Continue
and Ask Question behaviors.

Medium and low engagement adaptation additionally passed
controlled integration tests in the final implementation.

### Interpretation of Results

The tests verify the functional behavior of the implementation.
They do not establish empirical recommendation accuracy,
human engagement classification accuracy, speech recognition
accuracy across users, or improved visitor satisfaction.

Comparative evaluation against a fixed-script museum guide
remains planned for the final project milestone.

## 13. Checkpoint 2 Documentation

The Checkpoint 2 deliverables document the final speech-enabled
hierarchical recommendation implementation, modular software
architecture, interaction state machine, Bayesian networks,
verification results and current limitations.

### Submission Deliverables

- [Software Architecture PDF](milestone_2/EngageBot_Milestone2_Software_Architecture.pdf)
- [Component Demonstrations ZIP](milestone_2/EngageBot_Milestone2_Demonstrations.zip)

### Demonstration Contents

The demonstration archive contains five individual MP4 recordings
and a supplementary Bayesian verification PDF.

| File | Demonstrated Functionality |
|---|---|
| `01_Visitor_Perception.mp4` | Face detection, presence confirmation and temporary face-loss recovery |
| `02_Speech_Interaction.mp4` | Spoken dialogue, multimodal behavior, hierarchical recommendation and engagement adaptation |
| `03_Dialogue_Robustness.mp4` | Invalid input handling, abusive language filtering and polite termination |
| `04_Medium_Engagement.mp4` | Controlled medium-engagement scenario and question-based adaptation |
| `05_Low_Engagement.mp4` | Controlled low-engagement scenario and shortened explanation |
| `06_Bayesian_Verification.pdf` | Bayesian network structures, conditional probability tables, test commands and complete terminal outputs |

The recordings have a combined duration of approximately eight
minutes and are provided individually for component-level review.

Medium- and low-engagement demonstrations use controlled evidence
rather than live engagement measurements.

### Final Verification

| Verification Category | Passed |
|---|---:|
| Network A recommendation scenarios | 12/12 |
| Network A influence checks | 2/2 |
| Network B engagement scenarios | 8/8 |
| Network B influence and missing-evidence checks | 4/4 |
| Integration tests | 11/11 |
| **Total** | **37/37** |

All automated functional checks passed. The demonstration archive
also passed its ZIP integrity verification.

---

## 14. Current Limitations

- Frontal face visibility is an orientation proxy rather than
  direct eye-gaze tracking.
- Webcam monitoring occurs at selected interaction stages rather
  than continuously throughout the conversation.
- Continuous visitor-loss recovery during dialogue is not implemented.
- Missing frontal face detection does not establish that the visitor
  is looking away.
- Offline speech recognition can misrecognize individual words.
- Speech and keyboard fallback are sequential rather than simultaneous.
- Regular dialogue does not automatically terminate after silence;
  keyboard fallback or visitor input may still be required.
- Preference extraction and language filtering are keyword-based.
- Topic acceptance supports a limited set of recognized expressions.
- Bayesian conditional probability tables are heuristic and
  have not been calibrated using empirical visitor data.
- Secondary recommendation preferences influence probabilities
  but do not override the primary interest under complete evidence.
- Topic selection within each exhibit follows a fixed ordering.
- The six topics contain illustrative museum descriptions.
- The application handles one visitor session per execution.
- Speech synthesis is macOS-specific.
- Exact speech-motion synchronization has not been measured.
- Cross-platform execution and diverse-user speech performance
  have not been comprehensively evaluated.
- Comparative evaluation against a fixed-script guide remains pending.

## 15. Planned Improvements

The following improvements are reserved for the final project
milestone rather than Checkpoint 2:

- Continuous visitor perception and session recovery.
- Improved head orientation and engagement observations.
- Simultaneous speech and keyboard input arbitration.
- More flexible conversational input handling.
- Improved speech recognition robustness.
- Expanded museum content and topic preference modeling.
- Cross-platform speech synthesis.
- Automatic management of subsequent visitor sessions.
- Expanded regression and human-interaction testing.
- Comparative evaluation against a fixed-script museum guide.
- Empirical assessment of recommendation and engagement models.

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
