"""Entry point.

  python -m engagebot                                   live: webcam + typed replies
  python -m engagebot --scenario scenarios/demo.json    scripted visitor
  ... --record media/demo.mp4                           also save a video
"""
import argparse
import time

from .behavior import BehaviorRealizer
from .controller import InteractionController
from .perception import Percept
from .speech import Speaker
from .ui import HEIGHT, ROBOT_W, WIDTH, Dashboard

FPS = 20
WINDOW = "EngageBot"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(prog="engagebot", description="EngageBot museum guide")
    parser.add_argument("--scenario", help="JSON file with a scripted visitor (no webcam used)")
    parser.add_argument("--record", metavar="MP4", help="save the dashboard and speech as a video")
    parser.add_argument("--camera", default="0", help="webcam index (or video file) for live mode")
    parser.add_argument("--no-sim", action="store_true", help="run without qiBullet")
    parser.add_argument("--no-window", action="store_true", help="do not open any window (scripted only)")
    parser.add_argument("--no-audio", action="store_true", help="subtitles only")
    parser.add_argument("--max-seconds", type=float, default=600)
    args = parser.parse_args(argv)
    if args.no_window and not args.scenario:
        parser.error("--no-window needs --scenario")
    return args


class Keyboard:
    """Collects typed replies from the dashboard window."""

    def __init__(self):
        self.text, self.quit = "", False

    def feed(self, key):
        if key == 27:
            self.quit = True
        elif key in (10, 13):
            sent, self.text = self.text.strip(), ""
            return sent or None
        elif key == 8:
            self.text = self.text[:-1]
        elif 32 <= key < 127:
            self.text += chr(key)
        return None


def run(args):
    live = args.scenario is None
    # a scripted recording runs on a virtual clock, as fast as rendering allows
    realtime = live or not args.record

    if live:
        from .perception import WebcamPerception
        source = WebcamPerception(int(args.camera) if args.camera.isdigit() else args.camera)
    else:
        from .perception import ScriptedVisitor
        source = ScriptedVisitor(args.scenario)

    if args.no_sim:
        from .robot import NullRobot
        robot = NullRobot()
    else:
        from .robot import PepperSim
        robot = PepperSim(gui=not args.no_window)

    voice = Speaker(not args.no_audio, play=realtime)
    visitor_voice = Speaker(not args.no_audio, play=realtime, voice="David")
    controller = InteractionController()
    realizer = BehaviorRealizer(robot, voice)
    dashboard = Dashboard("webcam" if live else "scripted, no camera")
    keyboard = Keyboard()
    # live mode renders smaller (and upscales) to keep the frame rate up
    render_size = (600, 540) if live else (ROBOT_W, HEIGHT)
    recorder = None
    if args.record:
        from .recorder import Recorder
        recorder = Recorder(args.record, (WIDTH, HEIGHT), FPS)
    if not args.no_window:
        import cv2
    for _ in range(FPS):  # let the joints settle in the rest pose before the first frame
        realizer.update(0.0, 1.0 / FPS, Percept())

    start, frame_index, previous, done_at = time.monotonic(), 0, 0.0, None
    subtitle, subtitle_until = None, 0.0
    try:
        while True:
            now = time.monotonic() - start if realtime else frame_index / FPS
            dt = min(now - previous, 0.25)
            previous = now
            busy = realizer.busy(now)

            if live:
                percept, heard = source.read(), None
            else:
                percept = source.read(now)
                heard = source.listen(controller, now, visitor_voice, busy)

            if not args.no_window:
                key = cv2.waitKey(1)
                if key != -1:
                    typed = keyboard.feed(key & 0xFF)
                    heard = typed or heard
                if keyboard.quit:
                    break

            line = heard if live else source.current_line(now)
            if line:
                subtitle, subtitle_until = ("Visitor", line), now + (2.0 if live else 0.8)
            for command in controller.tick(now, percept, heard, busy):
                realizer.execute(command, now)
                if command[0] == "say":
                    subtitle, subtitle_until = ("Robot", command[1]), now + 1e9
                    if not live:
                        source.on_robot_says(controller, command[1], now)
            if subtitle and subtitle[0] == "Robot" and not realizer.speaking(now - 0.6):
                subtitle = None
            if subtitle and subtitle[0] == "Visitor" and now > subtitle_until:
                subtitle = None

            realizer.update(now, dt, percept)
            frame = dashboard.compose(robot.render(*render_size), percept, controller,
                                      realizer, subtitle, keyboard.text if live else None)
            if recorder:
                recorder.add(frame, now)
            if not args.no_window:
                cv2.imshow(WINDOW, frame[:, :, ::-1])

            frame_index += 1
            if controller.state == "DONE" and done_at is None:
                done_at = now
            if (not live and done_at is not None and now - done_at > 2.5) or now > args.max_seconds:
                break
            if realtime:
                time.sleep(max(0.0, frame_index / FPS - (time.monotonic() - start)))
    finally:
        if recorder:
            recorder.close(sorted(voice.clips + visitor_voice.clips))
            print(f"Saved {args.record}")
        source.close()
        robot.close()
        if not args.no_window:
            cv2.destroyAllWindows()
    return controller


def main(argv=None):
    controller = run(parse_args(argv))
    print("\n--- transcript ---")
    for speaker, text in controller.log:
        print(f"{speaker:>8}: {text}")


if __name__ == "__main__":
    main()
