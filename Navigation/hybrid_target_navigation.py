"""Steer to a red target with OpenCV, asking Gemini only if detection fails."""

import os

import cv2

from pioneer.commands import parse_action
from pioneer.robot import Pioneer
from pioneer.seeker import TargetSeeker
from pioneer.vision import decode_sensor_image

PROMPT = """This is a top-down image of a grey robot and small red objects.
Choose the robot's next move toward the nearest red object.
Reply with one word: LEFT, RIGHT, FORWARD, SEARCH or STOP.
"""

FALLBACK = {
    "LEFT": (-1.2, 1.2, 0.7),
    "RIGHT": (1.2, -1.2, 0.7),
    "FORWARD": (2.0, 2.0, 0.7),
    "SEARCH": (-1.0, 1.0, 0.7),
}


def ask_gemini(gemini, image):
    try:
        return parse_action(gemini.ask(PROMPT, image))
    except Exception as error:
        print(f"Gemini error: {error}")
        return None


def make_gemini():
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
    if not os.getenv("GEMINI_API_KEY"):
        print("No GEMINI_API_KEY, so running with OpenCV only.")
        return None
    from pioneer.gemini import Gemini

    return Gemini()


def main():
    gemini = make_gemini()
    seeker = TargetSeeker()
    lost = 0
    with Pioneer() as robot:
        sensor = robot.sim.getObject("/visionSensor")
        print("Press q or Escape in the camera window to exit.")
        while True:
            image = decode_sensor_image(*robot.sim.getVisionSensorImg(sensor))
            cv2.imshow("Overhead camera", image)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
            step = seeker.step(image)
            if step.status == "arrived":
                print("Target reached.")
                break
            if step.status != "lost":
                lost = 0
                print(f"{step.status}: {step.seconds:.1f} s")
                robot.drive_for(step.left, step.right, step.seconds)
                continue
            lost += 1
            seeker = TargetSeeker()
            action = "SEARCH"
            if lost > 5 and gemini and gemini.limit.ready():
                action = ask_gemini(gemini, image)
                print(f"Gemini fallback: {action}")
            if action in FALLBACK:
                robot.drive_for(*FALLBACK[action])
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
