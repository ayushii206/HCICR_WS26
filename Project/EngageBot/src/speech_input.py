"""EngageBot: Offline visitor speech recognition."""

import json
import queue
import time
from pathlib import Path

import sounddevice as sd
from vosk import Model, KaldiRecognizer, SetLogLevel


class SpeechInput:
    """Convert spoken visitor responses into text."""

    DEFAULT_MODEL = (
        Path.home()
        / ".cache/engagebot/models"
        / "vosk-model-small-en-us-0.15"
    )

    def __init__(self, model_path=None, timeout=8.0):
        self.model_path = Path(model_path or self.DEFAULT_MODEL)
        self.timeout = timeout

        if not self.model_path.is_dir():
            raise FileNotFoundError(
                f"Speech model not found: {self.model_path}"
            )

        SetLogLevel(-1)

        print("[Speech] Loading English recognition model...")
        self.model = Model(str(self.model_path))

        device = sd.query_devices(kind="input")
        self.sample_rate = int(device["default_samplerate"])

        print(f"[Speech] Microphone: {device['name']}")
        print(f"[Speech] Sample rate: {self.sample_rate} Hz")
        print("[Speech] Recognition ready.")

    def listen(self, timeout=None):
        """Listen for one utterance and return recognized text."""

        timeout = self.timeout if timeout is None else timeout
        audio_queue = queue.Queue()

        recognizer = KaldiRecognizer(
            self.model,
            self.sample_rate
        )

        def audio_callback(indata, frames, time_info, status):
            audio_queue.put(bytes(indata))

        text = ""

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=int(self.sample_rate * 0.1),
            dtype="int16",
            channels=1,
            callback=audio_callback
        ):
            print("[Speech] Listening... Speak now.", flush=True)

            deadline = time.monotonic() + timeout

            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()

                try:
                    data = audio_queue.get(
                        timeout=max(0.0, min(0.2, remaining))
                    )
                except queue.Empty:
                    continue

                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "").strip()

                    if text:
                        break

            if not text:
                result = json.loads(recognizer.FinalResult())
                text = result.get("text", "").strip()

        if text:
            print(f"[Speech] Recognized: {text!r}")
        else:
            print("[Speech] No speech recognized.")

        return text

    def read(self, prompt="Visitor: "):
        """Provide speech input with a keyboard fallback."""

        print(prompt, flush=True)

        try:
            response = self.listen()
        except (sd.PortAudioError, OSError) as exc:
            print(f"[Speech] Microphone unavailable: {exc}")
            response = ""

        if response:
            return response

        print("[Speech] Switching to keyboard input.")
        return input("Visitor (keyboard): ").strip()


def main():
    """Standalone microphone and speech recognition tests."""

    speech = SpeechInput()

    tests = [
        "Technology",
        "Detailed",
        "Long",
        "Yes",
        "No",
        "I am interested in robotics",
        "SILENCE"
    ]

    print("\n" + "=" * 60)
    print("ENGAGEBOT - SPEECH INPUT DEMONSTRATION")
    print("=" * 60)

    for index, expected in enumerate(tests, start=1):

        print(f"\n--- Test {index}/{len(tests)} ---")

        if expected == "SILENCE":
            print("Remain silent until the timeout.")
        else:
            print(f"Please say: {expected}")

        input("Press Enter when ready...")

        started = time.monotonic()
        result = speech.listen()
        elapsed = time.monotonic() - started

        passed = (
            not result
            if expected == "SILENCE"
            else result.lower() == expected.lower()
        )

        print(f"Expected   : {expected}")
        print(f"Recognized : {result or '(empty)'}")
        print(f"Duration   : {elapsed:.1f}s")
        print(f"Result     : {'PASS' if passed else 'REVIEW'}")

    print("\n--- Keyboard fallback test ---")
    print("Remain silent, then enter a response using the keyboard.")

    response = speech.read()
    print(f"Final response: {response!r}")

    print("\nSPEECH INPUT TESTING COMPLETED")


if __name__ == "__main__":
    main()
