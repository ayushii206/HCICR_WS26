"""Text to speech through the offline Windows voices (SAPI).

Every utterance is rendered to a WAV file first: that gives its exact duration
for gesture timing, and lets the recorder put it on the video's sound track.
Without SAPI (or with audio off) durations are estimated and nothing is heard.
"""
import itertools
import os
import tempfile
import wave


class Speaker:
    def __init__(self, enabled=True, play=True, voice="Zira", rate=1):
        self.clips = []  # [start, end, path]
        self.play = play
        self._folder = tempfile.mkdtemp(prefix="engagebot_tts_")
        self._count = itertools.count()
        self._voice = None
        if enabled:
            try:
                import win32com.client
                self._win32 = win32com.client
                self._voice = win32com.client.Dispatch("SAPI.SpVoice")
                for token in self._voice.GetVoices():
                    if voice.lower() in token.GetDescription().lower():
                        self._voice.Voice = token
                self._voice.Rate = rate
            except Exception as error:  # no Windows speech: continue silently
                print(f"Speech output unavailable ({error}); showing subtitles only.")

    def synthesize(self, text):
        """Return (wav path or None, duration in seconds)."""
        if self._voice is None:
            return None, 0.6 + len(text.split()) / 2.7
        path = os.path.join(self._folder, f"{next(self._count):04d}.wav")
        stream = self._win32.Dispatch("SAPI.SpFileStream")
        stream.Format.Type = 22  # 22 kHz, 16 bit, mono
        stream.Open(path, 3)  # create for writing
        self._voice.AudioOutputStream = stream
        self._voice.Speak(text)
        stream.Close()
        with wave.open(path) as clip:
            return path, clip.getnframes() / clip.getframerate()

    def say(self, text, now):
        path, duration = self.synthesize(text)
        if path:
            self.clips.append([now, now + duration, path])
            if self.play:
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        return duration

    def stop(self, now):
        """Cut the current utterance, both audibly and on the sound track."""
        if self.clips:
            self.clips[-1][1] = min(self.clips[-1][1], now)
        if self.play and self._voice is not None:
            import winsound
            winsound.PlaySound(None, winsound.SND_PURGE)
