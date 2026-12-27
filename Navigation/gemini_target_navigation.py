"""Let Gemini steer the Pioneer to a red object from the overhead camera."""

import time

import cv2

from pioneer.commands import parse_action
from pioneer.gemini import Gemini
from pioneer.robot import Pioneer
from pioneer.vision import decode_sensor_image

PROMPT = """This is a top-down image of a grey robot and small red objects.
Guide the robot to the nearest red object.
Reply with one word: LEFT, RIGHT, FORWARD or STOP.
Use STOP only when the robot touches a red object.
"""

ACTIONS = {
    "LEFT": (-1.2, 1.2, 1.2),
    "RIGHT": (1.2, -1.2, 1.2),
    "FORWARD": (2.0, 2.0, 2.5),
}


def main():
    gemini = Gemini()
    with Pioneer() as robot:
        sensor = robot.sim.getObject("/visionSensor")
        print("Press q or Escape in the camera window to exit.")
        while True:
            image = decode_sensor_image(*robot.sim.getVisionSensorImg(sensor))
            cv2.imshow("Overhead camera", image)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
            if not gemini.limit.ready():
                time.sleep(0.05)
                continue
            try:
                action = parse_action(gemini.ask(PROMPT, image))
            except Exception as error:
                print(f"Gemini error: {error}")
                continue
            print(f"Gemini: {action}")
            if action == "STOP":
                print("Gemini reports that the robot has arrived.")
                break
            if action in ACTIONS:
                robot.drive_for(*ACTIONS[action])
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
