"""Drive the Pioneer by showing fingers to a webcam."""

from collections import deque

import cv2
import mediapipe as mp

from pioneer.commands import MOTIONS, finger_motion
from pioneer.gestures import raised_fingers, smoothed_count
from pioneer.robot import Pioneer

WINDOW = "Gesture control - Pioneer P3-DX"


def main():
    drawing = mp.solutions.drawing_utils
    hand_model = mp.solutions.hands
    history = deque(maxlen=5)
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    try:
        with (
            Pioneer() as robot,
            hand_model.Hands(
                max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7
            ) as hands,
        ):
            print("0 fingers stop, 1 forward, 2 backward, 3 right, 4 or 5 left. q exits.")
            while True:
                ok, frame = camera.read()
                if not ok:
                    print("No webcam image.")
                    break
                frame = cv2.flip(frame, 1)
                result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                motion = "stop"
                if result.multi_hand_landmarks:
                    hand = result.multi_hand_landmarks[0]
                    side = result.multi_handedness[0].classification[0].label
                    drawing.draw_landmarks(frame, hand, hand_model.HAND_CONNECTIONS)
                    history.append(raised_fingers(hand.landmark, side))
                    motion = finger_motion(smoothed_count(history))
                else:
                    history.clear()
                robot.drive(*MOTIONS[motion])
                cv2.putText(frame, motion, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 255, 0), 2)
                cv2.imshow(WINDOW, frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
