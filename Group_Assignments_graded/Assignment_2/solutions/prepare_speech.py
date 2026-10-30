from gtts import gTTS


def generate_speech(text, filename):
    """Generate and save speech audio for Pepper."""
    tts = gTTS(text=text, lang="en")
    tts.save(filename)
    print(f"Created: {filename}")


if __name__ == "__main__":
    generate_speech("Hello!", "hello.mp3")
    generate_speech(
        "Glad to see you!",
        "glad_to_see_you.mp3"
    )
