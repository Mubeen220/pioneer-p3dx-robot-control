"""Drive the Pioneer with single spoken words."""

from pioneer.commands import MOTIONS, match_spoken_command
from pioneer.robot import Pioneer
from pioneer.speech import Listener


def main():
    listener = Listener()
    with Pioneer() as robot:
        print("Say forward, back, left, right, stop or exit.")
        while True:
            try:
                text = listener.listen(phrase_seconds=3)
            except ConnectionError as error:
                print(f"{error}. Stopping the robot.")
                robot.stop()
                continue
            if not text:
                continue
            command = match_spoken_command(text)
            if command == "exit":
                break
            if command is None:
                print("Command not recognized. Try again.")
                continue
            robot.drive(*MOTIONS[command])
            print(f"Motion: {command}")


if __name__ == "__main__":
    main()
