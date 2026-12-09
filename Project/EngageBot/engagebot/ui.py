"""Dashboard: robot view, visitor view and what the networks currently believe."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, ROBOT_W = 1280, 720, 800
BG, PANEL, INK, MUTED = (22, 26, 34), (32, 38, 49), (236, 239, 244), (150, 160, 176)
ACCENT, GOOD, WARN, BAR = (255, 176, 59), (108, 200, 140), (232, 108, 98), (92, 148, 230)


def _font(size, bold=False):
    for name in (["segoeuib.ttf", "DejaVuSans-Bold.ttf"] if bold else ["segoeui.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


class Dashboard:
    def __init__(self, source_label):
        self.source_label = source_label
        self.small, self.body = _font(14), _font(17)
        self.bold, self.title = _font(17, True), _font(22, True)
        self.sub = _font(21)
        self._panel_key = self._panel_image = None
        self._wrapped = {}

    def compose(self, robot_rgb, percept, controller, realizer, subtitle, typed=None):
        canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
        if robot_rgb.shape[:2] != (HEIGHT, ROBOT_W):
            robot_rgb = cv2.resize(robot_rgb, (ROBOT_W, HEIGHT))
        canvas.paste(Image.fromarray(np.ascontiguousarray(robot_rgb)), (0, 0))
        canvas.paste(self._panel(percept, controller), (ROBOT_W, 0))
        if percept.frame is not None:
            height, width = percept.frame.shape[:2]
            scale = min(200 / width, 132 / height)
            small = cv2.resize(percept.frame, (int(width * scale), int(height * scale)))
            canvas.paste(Image.fromarray(small[:, ::-1, ::-1].copy()), (830, 48))  # mirrored, BGR->RGB
        draw = ImageDraw.Draw(canvas, "RGBA")
        draw.rectangle((0, 0, ROBOT_W, 40), fill=(0, 0, 0, 150))
        draw.text((16, 7), "EngageBot  |  simulated Pepper (qiBullet)", font=self.title, fill=INK)
        if realizer.gesture:
            draw.text((ROBOT_W - 190, 11), f"gesture: {realizer.gesture}", font=self.body, fill=ACCENT)
        self._subtitle(draw, subtitle, typed)
        return np.asarray(canvas)

    def _panel(self, percept, controller):
        """The right hand side, redrawn only when something on it changes."""
        key = (percept.present, percept.gaze_toward, percept.frame is None, controller.presence.status,
               controller.paused, controller.state, controller.exhibit, str(controller.preferences),
               str(controller.exhibit_probs), str(controller.engagement_probs),
               str(controller.behavior_probs), str(controller.evidence))
        if key != self._panel_key:
            canvas = Image.new("RGB", (WIDTH, HEIGHT), BG)
            draw = ImageDraw.Draw(canvas, "RGBA")
            self._visitor(draw, percept, controller)
            self._state(draw, controller)
            self._network_a(draw, controller)
            self._network_b(draw, controller)
            self._panel_key = key
            self._panel_image = canvas.crop((ROBOT_W, 0, WIDTH, HEIGHT))
        return self._panel_image

    def _wrap(self, draw, text, font, width):
        if (text, width) not in self._wrapped:
            self._wrapped[text, width] = self._split(draw, text, font, width)
        return self._wrapped[text, width]

    def _split(self, draw, text, font, width):
        lines, line = [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if draw.textlength(trial, font=font) > width and line:
                lines.append(line)
                line = word
            else:
                line = trial
        return lines + [line] if line else lines

    def _subtitle(self, draw, subtitle, typed):
        if subtitle:
            speaker, text = subtitle
            lines = self._wrap(draw, text, self.sub, ROBOT_W - 70)
            top = HEIGHT - 50 - 28 * len(lines) - (40 if typed is not None else 0)
            draw.rectangle((16, top, ROBOT_W - 16, top + 38 + 28 * len(lines)), fill=(0, 0, 0, 185))
            draw.text((32, top + 6), speaker, font=self.bold, fill=ACCENT if speaker == "Robot" else GOOD)
            for i, line in enumerate(lines):
                draw.text((32, top + 30 + 28 * i), line, font=self.sub, fill=INK)
        if typed is not None:
            draw.rectangle((16, HEIGHT - 44, ROBOT_W - 16, HEIGHT - 10), fill=(255, 255, 255, 230))
            draw.text((28, HEIGHT - 39), f"Type your reply, Enter to send:  {typed}_", font=self.body, fill=BG)

    def _visitor(self, draw, percept, controller):
        box = (816, 12, 1264, 192)
        draw.rounded_rectangle(box, 10, fill=PANEL)
        draw.text((830, 18), f"Visitor  ({self.source_label})", font=self.bold, fill=INK)
        if percept.frame is None:  # the webcam image is pasted by compose()
            self._face(draw, percept)
        gaze = "toward robot" if percept.gaze_toward else "away"
        rows = [("face", "detected" if percept.present else "not detected", GOOD if percept.present else WARN),
                ("head", gaze if percept.present else "-", GOOD if percept.gaze_toward else WARN),
                ("presence", controller.presence.status, INK)]
        for i, (key, value, color) in enumerate(rows):
            draw.text((1052, 62 + 34 * i), key, font=self.small, fill=MUTED)
            draw.text((1124, 59 + 34 * i), value, font=self.body, fill=color)

    def _face(self, draw, percept):
        if not percept.present:
            draw.rounded_rectangle((850, 52, 990, 176), 12, outline=MUTED)
            draw.text((884, 104), "no face", font=self.body, fill=MUTED)
            return
        turn = 0 if percept.gaze_toward else 22
        draw.ellipse((868, 52, 972, 176), fill=(214, 186, 160))
        for x in (900, 938):
            draw.ellipse((x + turn - 7, 96, x + turn + 7, 110), fill=BG)
        draw.line((920 + turn, 112, 920 + turn * 1.5, 132), fill=(150, 110, 90), width=4)
        draw.arc((900 + turn, 130, 940 + turn, 154), 20, 160, fill=BG, width=3)

    def _bars(self, draw, x, y, probabilities, labels):
        best = max(probabilities, key=probabilities.get) if probabilities else None
        for i, (key, label) in enumerate(labels):
            p = probabilities.get(key, 0.0)
            row = y + 25 * i
            draw.text((x, row), label, font=self.body, fill=INK if key == best else MUTED)
            draw.rounded_rectangle((x + 130, row + 5, x + 370, row + 19), 6, fill=(55, 63, 78))
            if p > 0.02:
                draw.rounded_rectangle((x + 130, row + 5, x + 130 + 240 * p, row + 19), 6,
                                       fill=ACCENT if key == best else BAR)
            draw.text((x + 382, row), f"{p:.2f}" if probabilities else "--", font=self.body, fill=INK)

    def _state(self, draw, controller):
        draw.rounded_rectangle((816, 202, 1264, 250), 10, fill=PANEL)
        state = "PAUSED (face lost)" if controller.paused else controller.state
        draw.text((830, 213), "Controller state", font=self.body, fill=MUTED)
        draw.text((980, 210), state, font=self.title, fill=ACCENT)

    def _network_a(self, draw, controller):
        draw.rounded_rectangle((816, 260, 1264, 420), 10, fill=PANEL)
        draw.text((830, 268), "Network A: exhibit recommendation", font=self.bold, fill=INK)
        known = ", ".join(f"{k}={v}" for k, v in controller.preferences.items()) or "no preferences yet"
        draw.text((830, 292), known, font=self.small, fill=MUTED)
        self._bars(draw, 830, 320, controller.exhibit_probs,
                   [("technology", "technology"), ("art", "art"), ("history", "history")])
        if controller.exhibit:
            draw.text((830, 396), f"explaining: {controller.exhibit}", font=self.small, fill=ACCENT)

    def _network_b(self, draw, controller):
        draw.rounded_rectangle((816, 430, 1264, 708), 10, fill=PANEL)
        draw.text((830, 438), "Network B: engagement-aware adaptation", font=self.bold, fill=INK)
        evidence = "   ".join(f"{k}: {v}" for k, v in controller.evidence.items()) \
            or "assessed after each explanation segment"
        draw.text((830, 462), evidence, font=self.small, fill=MUTED)
        draw.text((830, 486), "Engagement", font=self.small, fill=MUTED)
        self._bars(draw, 830, 505, controller.engagement_probs,
                   [("high", "high"), ("medium", "medium"), ("low", "low")])
        draw.text((830, 590), "Adaptive behaviour", font=self.small, fill=MUTED)
        self._bars(draw, 830, 610, controller.behavior_probs,
                   [("continue", "continue"), ("ask_question", "ask question"), ("shorten", "shorten")])
