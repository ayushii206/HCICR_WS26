# EngageBot: An Adaptive Social Robot for Personalized Museum Experiences

**Every visitor, a unique experience.**

HCICR group project — MSc Autonomous Systems, Hochschule Bonn-Rhein-Sieg (WS 2026/27).

Team: Ayushi Arora, Hari Mohan, Saloni Pathak.

This branch (`engagebot-dashboard-mediapipe`) preserves the independent dashboard-based prototype of EngageBot. It uses a simulated Pepper robot, MediaPipe face and head-orientation estimation, Bayesian exhibit recommendations, and engagement-aware dialogue adaptation.

## Features

- Simulated museum environment with Pepper (qiBullet/PyBullet).
- Webcam face detection, head orientation estimation, presence confirmation and temporary face-loss handling.
- Typed preference collection, input validation and abusive-language filtering.
- Bayesian Network A for personalized exhibit recommendations and alternative exhibits.
- Bayesian Network B for engagement-aware behaviour selection: continue, ask a question or shorten the explanation.
- State-machine interaction controller with interruption recovery and session reset.
- Robot gestures, reactive head tracking, Windows speech synthesis and subtitles.
- Graphical dashboard with inference probabilities, scripted visitor scenarios and video recording.

## Checkpoint 2 — 10 December 2026

| Deliverable | File |
|---|---|
| Updated proposal including software architecture (Section 7) | [HCICR_Project_proposal_checkpoint2.pdf](milestone_2/HCICR_Project_proposal_checkpoint2.pdf) |
| Standalone architecture diagram | [EngageBot_architecture.pdf](milestone_2/EngageBot_architecture.pdf) |
| Recorded scripted demonstration | [EngageBot_demo.mp4](milestone_2/EngageBot_demo.mp4) |

The recording uses a scripted visitor, not a live webcam. It demonstrates the interaction controller, Bayesian inference, gestures, dialogue recovery and farewell. The architecture distinguishes implemented components from planned speech recognition.

## Installation

Run the following commands from `Project/EngageBot/` in this branch. Use a separate environment rather than reusing another implementation's virtual environment.

### Windows (original setup)

```powershell
powershell -ExecutionPolicy Bypass -File setup_env.ps1
```

The script creates a local Conda-based `.venv` using micromamba, installs dependencies and prompts for acceptance of the SoftBank Robotics licence for Pepper model resources. Do not redistribute or commit these model files. Windows SAPI is used for speech synthesis.

### macOS (tested on Intel MacBook Pro)

Python 3.10.22 was used successfully for the independent review:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install pybullet==3.2.7 qibullet==1.4.6
python -m pip check
```

The review machine already had access to the licensed Pepper model resources. A fresh installation may require a separate resource setup and licence acceptance; this was not tested on a clean macOS machine. Allow webcam access when prompted. Use `--no-audio` on macOS, because the current speech backend is Windows-specific.

### Alternative Conda setup (macOS/Linux)

The original environment configuration is retained:

```bash
conda env create -f environment.yml
conda activate engagebot
python -m pip install --no-deps qibullet==1.4.6
```

This alternative and Linux execution were not independently tested during the macOS review.

## Run the application

### Windows

```powershell
.\run.bat
.\run.bat --scenario scenarios\demo.json
.\run.bat --record media\my_run.mp4
```

### macOS

Activate the virtual environment first. Run the scripted demonstration or the live webcam mode:

```bash
python -m engagebot --scenario scenarios/demo.json --no-audio
python -m engagebot --no-audio
```

For a lightweight scripted check without robot physics or GUI windows (not a substitute for the simulation test):

```bash
python -m engagebot --scenario scenarios/demo.json --no-audio --no-sim --no-window
```

Type replies in the EngageBot dashboard window and press Enter to submit. Leave the separate PyBullet window open during normal simulation. Press Esc in the dashboard or Ctrl+C in the terminal to exit.

### Record a new demonstration

On Windows, with speech available:

```powershell
.\run.bat --scenario scenarios\demo.json --record media\demo.mp4
```

On macOS, with subtitles only:

```bash
python -m engagebot --scenario scenarios/demo.json --no-audio --record media/demo.mp4
```

The commands write a new recording outside the archived Checkpoint 2 deliverables. The macOS recording and headless commands are supported by the implementation but were not independently run during the review.

## Automated tests and verification

Use the active project environment (on Windows, substitute `.venv\python.exe` for `python`):

```bash
python -m pytest tests/test_engagebot.py -v
python -m pytest tests/test_simulation.py -v
```

Independent macOS review, 9 December 2026:

| Test or check | Result |
|---|---|
| Dependency consistency (`pip check`) | No broken requirements |
| Logic, Bayesian inference, language, gestures and controller tests | 27/27 passed (0.34 s) |
| Pepper gesture stability simulation test | 1/1 passed (6.79 s) |
| Complete scripted demonstration | Completed successfully with subtitles |
| Live webcam and visitor detection | Observed working |
| Complete unscripted visitor interaction | Not yet verified end to end |
| Audible macOS speech | Not supported by current backend |

Tested environment: Python 3.10.22, NumPy 1.26.4, pyAgrum 1.7.1, MediaPipe 0.10.21, OpenCV contrib 4.11.0.86, PyBullet 3.2.7, qiBullet 1.4.6 and pytest 9.2.0. All 28 automated tests passed without modifying the implementation. Passing these tests does not establish real-world gaze accuracy or user-study performance.

## Code map

| File or directory | Responsibility |
|---|---|
| `engagebot/__main__.py` | Application entry point, runtime loop and keyboard input |
| `engagebot/perception.py` | Face detection, head orientation and scripted visitor |
| `engagebot/language.py` | Input validation, abuse filter and parsing |
| `engagebot/controller.py` | Interaction controller and face stability filter |
| `engagebot/networks.py` | Bayesian networks A and B |
| `engagebot/content.py` | Exhibit knowledge base |
| `engagebot/behavior.py` | Gesture library, behaviour realiser and head tracking |
| `engagebot/speech.py` | Text-to-speech (Windows SAPI) |
| `engagebot/robot.py` | Simulated Pepper (qiBullet) and simulation-free stand-in |
| `engagebot/ui.py` | Graphical dashboard |
| `engagebot/recorder.py` | Video recording |
| `scenarios/` | Scripted visitor demonstration |
| `tests/` | Automated logic and simulation tests |
| `docs/` | LaTeX architecture sources and PDF build script |
| `milestone_2/` | Archived checkpoint deliverables |

## Known limitations and next steps

- Head orientation is a proxy for gaze, not direct eye-gaze tracking.
- The archived demonstration uses a scripted visitor; complete live interaction and robustness testing remain pending.
- Responses are typed. Speech recognition is planned; macOS/Linux currently use subtitles rather than audible speech.
- The dashboard's backspace handling does not recognize the macOS Delete key observed during testing.
- The response timeout is eight seconds per attempt; a longer response window may improve typing usability.
- Continuous camera processing and simulation rendering caused substantial fan activity on the review laptop. CPU, GPU and thermal performance have not been benchmarked.
- Bayesian probabilities are heuristic design assumptions, not empirically learned or calibrated. Network A generally follows stated interest; time and detail preference mainly influence the alternative exhibit.
- Evaluation against a fixed-script guide, real visitor testing and refinement of the probability tables are planned for the final demonstration.

## Rebuild the architecture documents (optional)

The original `docs/build.py` requires `pdflatex`, `pdftoppm`, the Python package `pypdf` and the original `HCICR_Project_proposal.pdf` in the project root. That original PDF is not included in this branch's project directory. The script writes generated PDFs and PNG into `submission/`, not `milestone_2/`. The archived checkpoint files can be viewed without rebuilding.

Do not commit virtual environments, caches or licensed Pepper model resources.
