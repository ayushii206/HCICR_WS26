"""Writes the dashboard frames to MP4 and mixes the spoken audio underneath."""
import os
import subprocess
import wave

import imageio_ffmpeg
import numpy as np

AUDIO_RATE = 22050


class Recorder:
    def __init__(self, path, size, fps):
        self.path, self.fps, self.frames = path, fps, 0
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._silent = path + ".video.mp4"
        self._writer = imageio_ffmpeg.write_frames(
            self._silent, size, fps=fps, codec="libx264", pix_fmt_out="yuv420p",
            quality=7, macro_block_size=8)
        self._writer.send(None)

    def add(self, frame, now):
        """Repeat the frame as often as needed to keep the video on the clock."""
        due = int(round(now * self.fps)) + 1
        data = np.ascontiguousarray(frame)
        while self.frames < due:
            self._writer.send(data)
            self.frames += 1

    def close(self, clips):
        self._writer.close()
        if not clips:
            os.replace(self._silent, self.path)
            return
        track = np.zeros(int(self.frames / self.fps * AUDIO_RATE), dtype=np.int32)
        for start, end, wav_path in clips:
            with wave.open(wav_path) as clip:
                samples = np.frombuffer(clip.readframes(clip.getnframes()), dtype=np.int16)
            offset = int(start * AUDIO_RATE)
            length = min(len(samples), int((end - start) * AUDIO_RATE), len(track) - offset)
            if length > 0:
                track[offset:offset + length] += samples[:length]
        sound = self.path + ".audio.wav"
        with wave.open(sound, "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(AUDIO_RATE)
            out.writeframes(np.clip(track, -32768, 32767).astype(np.int16).tobytes())
        subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", self._silent,
             "-i", sound, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", self.path], check=True)
        os.remove(self._silent)
        os.remove(sound)
