# EngageBot

An adaptive museum guide on a simulated Pepper robot.
Ayushi Arora, Hari Mohan, Saloni Pathak.

## What to upload for Checkpoint 2

| Requirement | File |
|---|---|
| Architecture sketch with explanation (inside the proposal) | `submission/HCICR_Project_proposal_checkpoint2.pdf` (Section 7) |
| The sketch on its own | `submission/EngageBot_architecture.pdf` / `.png` |
| Screen recording of the robot | `submission/EngageBot_demo.mp4` |

## Setup (Windows, once)

```powershell
powershell -ExecutionPolicy Bypass -File setup_env.ps1
```

Creates `.venv` (a conda-forge environment, because PyBullet has no Windows
package on PyPI) and installs the Pepper model after you accept SoftBank
Robotics' licence. Do not share or commit the model files.
macOS / Linux: see `environment.yml` (no speech output there, subtitles only).

## Run

```powershell
.\run.bat                                     # live: your webcam, type replies, Esc quits
.\run.bat --scenario scenarios\demo.json      # scripted visitor, no camera
.\run.bat --record media\my_run.mp4           # live, and save a video of it
.venv\python.exe -m pytest                    # tests
python docs\build.py                          # rebuild the PDFs (pdflatex + pypdf)
```

A second window (the raw PyBullet view) opens next to the dashboard; leave it open.
Type into the dashboard window.

To re-create the submitted video:

```powershell
.\run.bat --scenario scenarios\demo.json --record submission\EngageBot_demo.mp4
```

## Code map

| File | Architecture component |
|---|---|
| `engagebot/perception.py` | face detection, head orientation, scripted visitor |
| `engagebot/language.py` | input validation, abuse filter, parsing |
| `engagebot/controller.py` | interaction controller, face stability filter |
| `engagebot/networks.py` | Bayesian networks A and B |
| `engagebot/content.py` | exhibit knowledge base |
| `engagebot/behavior.py` | gesture library, behaviour realiser, head tracking |
| `engagebot/speech.py` | text to speech |
| `engagebot/robot.py` | simulated Pepper (qiBullet) |
| `engagebot/ui.py`, `recorder.py` | dashboard and video |

## Known limits

- The submitted recording uses a scripted visitor. The webcam path was tested with
  a still portrait fed in as video, not yet with a live person.
- "Gaze" is head orientation, not eye gaze.
- Replies are typed; speech recognition is planned.
- Network probabilities are design assumptions, not fitted to data.
- Network A: the exhibit mostly follows the stated interest. Time and detail
  preference mainly change which alternative is offered.
