# HCICR Assignment 2 — Task 2: Multimodal Behaviour on Pepper

## Overview

This project implements the multimodal greeting from Figure 1 of the assignment using **Pepper in qiBullet**. It extends the waving and speech work from Assignment 1 and schedules the behaviours from a **BML inspired JSON specification**. It is a custom implementation of the assignments required behaviours, **not a general purpose, standards compliant BML engine**.

## Behaviour sequence

The timings below are relative to the start of the greeting (the initial camera/setup delay is excluded).

| Behaviour | Start (s) | End (s) |
| --- | ---: | ---: |
| Gaze towards the human (head tilt) | 0.00 | 4.00 |
| Wave with right hand | 1.00 | 3.50 |
| Speech: “Hello!” | 1.00 | 1.888 |
| Speech: “Glad to see you!!” | 3.50 | 4.94 |
| Head nod | 3.65 | 4.94 |
| Happy swirl | 5.50 | 11.50 |

Gaze begins first. Waving and “Hello!” begin together. Gaze continues briefly into the second utterance, while the nod overlaps with that utterance. The happy swirl takes place after the greeting.

## Files

| File | Purpose |
| --- | --- |
| `greeting_bml.json` | Behaviour types, parameters, and start/end times |
| `behavior.py` | Loads and validates the JSON specification |
| `bml_scheduler.py` | Produces the ordered start/end event schedule |
| `behavior_realizer.py` | Executes movements and audio from scheduled events |
| `main.py` | Starts the simulator, runs the sequence, resets Pepper, and prints verification output |
| `hello.mp3`, `glad_to_see_you.mp3` | Prerecorded speech audio |
| `test_bml.py` | Checks the required timing relationships |
| `pepper_demo_final.mov` | Final screen recording, if included in the submission |


## Requirements and setup

Developed and tested on an Intel Mac using Python **3.10.22**, qiBullet **1.4.6**, and PyBullet **3.2.7**. Speech is played using the macOS `afplay` command.

### Installation

1. Extract `Assignment_2_Submission.zip`.
2. Open a Terminal in the extracted folder containing `main.py`.
3. Create and activate a Python 3.10 virtual environment:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

4. Install the required dependencies:

```bash
python -m pip install qibullet==1.4.6 pybullet==3.2.7 numpy==2.2.6
```

qiBullet may require robot resources to be installed during the first launch.

## Running and testing

To verify BML synchronization:

```bash
python test_bml.py
```

Expected output:

```text
All BML synchronization tests passed!
```

To launch Pepper and execute the multimodal greeting:

```bash
python main.py
```

The qiBullet GUI opens automatically. After the camera/setup delay, Pepper performs the BML-scheduled greeting, including gaze, waving, speech, nodding, and a happy swirl.

After execution, Pepper returns to `StandInit`, and the program prints the final joint-position verification.

Press **Enter** in the Terminal to close the simulation.

## Implementation details and limitations

- **BML scheduling:** The JSON file is loaded as a Python dictionary. The scheduler generates start/end events and the realizer dispatches the supported behaviour types (`gaze`, `gesture`, `speech`, `head`, and `posture`). Timing tests validate the specification, not exact audio onset or physical motion.
- **Concurrency:** Speech playback is dispatched using a `ThreadPoolExecutor`; PyBullet motion commands remain on the main thread because concurrent/native base control calls caused segmentation faults during testing on this Mac.
- **Gaze:** As permitted by the assignment's assumption that the human stands in front, gaze is approximated by tilting Pepper's head; it is not vision based human tracking.
- **Swirl:** The qiBullet `move()` and `moveTo()` base commands crashed in this environment. The final swirl therefore uses PyBullet's direct simulated base pose rotation with raised arms. This is a visual simulation workaround, **not physically simulated wheel driven turning**.
- **Audio:** Speech MP3 files are prepared in advance to reduce synthesis delay during the greeting. Actual playback latency can vary.

## Submission

Includes the Python source files, JSON specification, both MP3 files, and the final demonstration recording in the Task 2 ZIP archive. The assignment notebook is submitted separately through the course's notebook submission interface as instructed.
