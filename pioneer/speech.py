"""Microphone input and spoken replies."""

import io
import time


class Listener:
    def __init__(self, language="en-IN"):
        import speech_recognition as sr

        self.sr = sr
        self.language = language
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.8)

    def listen(self, phrase_seconds):
        """Return the transcript, or None after silence or unclear speech.

        Raises ConnectionError when the recognition service cannot be reached.
        """
        print("Listening...")
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=phrase_seconds)
            text = self.recognizer.recognize_google(audio, language=self.language)
        except self.sr.WaitTimeoutError:
            return None
        except self.sr.UnknownValueError:
            print("Could not understand the audio.")
            return None
        except self.sr.RequestError as error:
            raise ConnectionError(f"Speech recognition failed: {error}") from error
        print(f"You said: {text}")
        return text


def speak(text):
    """Read text aloud. A speech failure never interrupts robot control."""
    if not text:
        return
    try:
        import pygame
        from gtts import gTTS

        if not pygame.mixer.get_init():
            pygame.mixer.init()
        audio = io.BytesIO()
        gTTS(text=text, lang="en").write_to_fp(audio)
        audio.seek(0)
        pygame.mixer.music.load(audio)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)
    except Exception as error:
        print(f"Could not speak the reply: {error}")
