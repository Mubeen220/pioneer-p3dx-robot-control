"""Drive the Pioneer with natural speech interpreted by Gemini."""

import re

from pioneer.commands import parse_wheel_reply
from pioneer.gemini import Gemini
from pioneer.robot import Pioneer
from pioneer.speech import Listener, speak

PROMPT = """You drive a Pioneer P3-DX, a differential-drive robot.
The user said: "{text}"

Choose the left and right wheel speeds.
- Positive is forward and negative is backward.
- Left slower than right turns left. Left faster than right turns right.
- Slow is about 0.5 and the maximum is 5.0.
- To stop, use 0, 0.

Reply on one line: left, right | a very short spoken confirmation
Example: 2.0, 2.0 | Moving forward
"""


def main():
    gemini = Gemini()
    listener = Listener(language="en-US")
    with Pioneer() as robot:
        speak("System online. I am ready to follow your commands.")
        while True:
            try:
                text = listener.listen(phrase_seconds=10)
                if not text:
                    continue
                if re.search(r"\b(quit|exit|shut down)\b", text.lower()):
                    break
                command = parse_wheel_reply(gemini.ask(PROMPT.format(text=text)))
            except Exception as error:
                print(f"{error}\nStopping the robot.")
                robot.stop()
                continue
            if command is None:
                print("Gemini gave no usable speeds. Stopping the robot.")
                robot.stop()
                continue
            left, right, reply = command
            robot.drive(left, right)
            print(f"Wheel speeds: left {left}, right {right}")
            speak(reply)
        robot.stop()
        speak("Shutting down.")


if __name__ == "__main__":
    main()
