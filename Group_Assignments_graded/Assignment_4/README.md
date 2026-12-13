# Assignment 4 – Interactive Reinforcement Learning

Human-Centered Interaction and Collaboration in Robotics (HCICR)
Winter Semester 2026/27

## Task 2 – TAMER Mountain Car

Implementation of human evaluative feedback for the Mountain Car
environment, with and without temporal credit assignment.

### Files

- `keyboard_feedback.py`: TAMER model and keyboard feedback interface.
- `train_false.py`: Training without credit assignment.
- `train_true.py`: Training with credit assignment.
- `evidence/`: Training recordings and experimental evidence.

### Dependencies

Install the required Python packages:

    pip install "gymnasium[classic-control]" numpy pygame scikit-learn

### Execution

    cd Task_2
    python train_false.py
    python train_true.py

### Keyboard Controls

- Space: Start training
- W: Positive feedback (+1)
- A: Negative feedback (-1)
- Esc: Stop training

The trained agent is evaluated over 30 test runs.

### Acknowledgement

Based on the original TAMER Hill Climb implementation by
Michal Stolarz and Ritwik Sinha:
https://github.com/ritwikc07/hill_climb_tamer

## Task 1 – Interactive Reinforcement Learning

The theoretical comparison of TAMER, SABL and COACH,
including application scenarios, is provided in WS4.ipynb.

## Task 2 – Experimental Results

| Metric | Without CA | With CA |
|---|---:|---:|
| Goal reached | Yes | Yes |
| Maximum position | 0.53 | 0.51 |
| Episode 1 steps | 182 | 180 |
| Episode 2 steps | 132 | 128 |
| Mean evaluation score | -130.9 | -140.1 |

Both configurations successfully reached the goal.
Recordings, screenshots and recorded results are available
in Task_2/evidence/.

## Task 3 – MAS Admission Assistant Architecture

Software architecture of the Rasa-based chatbot developed
in Assignment 3, following the architecture discussed
in Lecture 07.

- Task_3/MAS_Admission_Architecture.drawio: Editable diagram.
- Task_3/MAS_Admission_Architecture.png: Architecture image.
- Task_3/MAS_Admission_Architecture.pdf: PDF version.

## Completed Assignment

WS4.ipynb contains the written answers and experimental
discussion for all graded tasks.
