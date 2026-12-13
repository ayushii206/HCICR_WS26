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
