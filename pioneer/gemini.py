"""Small Gemini client that respects the free-tier request limit."""

import os
import time


class RateLimit:
    """Allow one call per interval, using an injectable clock for tests."""

    def __init__(self, interval, clock=time.monotonic):
        self.interval = interval
        self.clock = clock
        self.last = None

    def ready(self):
        now = self.clock()
        if self.last is not None and now - self.last < self.interval:
            return False
        self.last = now
        return True


class Gemini:
    def __init__(self):
        from dotenv import find_dotenv, load_dotenv

        load_dotenv(find_dotenv(usecwd=True))
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise SystemExit("GEMINI_API_KEY is not set. Copy .env.example to .env and add it.")

        from google import genai

        self.client = genai.Client(api_key=key)
        self.model = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
        self.limit = RateLimit(float(os.getenv("GEMINI_MIN_INTERVAL") or 13))

    def ask(self, prompt, image=None):
        contents = [prompt]
        if image is not None:
            import cv2
            from google.genai import types

            _, jpeg = cv2.imencode(".jpg", image)
            contents.append(types.Part.from_bytes(data=jpeg.tobytes(), mime_type="image/jpeg"))
        response = self.client.models.generate_content(model=self.model, contents=contents)
        return response.text or ""
