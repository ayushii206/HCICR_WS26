"""
HCICR Assignment 2
Convert BML-style behaviour descriptions into timed events.
"""

from behavior import BEHAVIORS


class BMLScheduler:
    """Build a chronological event schedule from a BML dictionary."""

    def __init__(self, specification):
        """Store the loaded BML specification."""
        self.specification = specification

    def build_events(self):
        """Generate start and end events for all behaviours."""
        events = []

        for behavior in self.specification["behaviors"]:
            behavior_type = behavior["type"]

            if behavior_type not in {
                "gaze", "gesture", "speech", "head", "posture"
            }:
                raise ValueError(
                    f"Unsupported BML behaviour: {behavior_type}"
                )

            # Every behaviour has a start and an end.
            events.append({
                "time": behavior["start"],
                "event": "start",
                "behavior": behavior
            })

            events.append({
                "time": behavior["end"],
                "event": "end",
                "behavior": behavior
            })

        # Sort events chronologically.
        # At identical timestamps, finish old behaviours first.
        events.sort(
            key=lambda e: (
                e["time"],
                0 if e["event"] == "end" else 1
            )
        )

        return events


if __name__ == "__main__":
    scheduler = BMLScheduler(BEHAVIORS)

    print("\nBML EVENT SCHEDULE")
    print("-" * 55)

    for item in scheduler.build_events():
        behavior = item["behavior"]
        print(
            f'{item["time"]:5.2f}s | '
            f'{item["event"]:5s} | '
            f'{behavior["type"]:8s} | '
            f'{behavior["id"]}'
        )
