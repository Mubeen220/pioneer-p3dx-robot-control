import os, time, io, base64
import cv2
import numpy as np
import pygame
from gtts import gTTS
from dotenv import load_dotenv
import google.generativeai as genai
from coppeliasim_zmqremoteapi_client import RemoteAPIClient


load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

pygame.mixer.init()


print("🔌 Connecting to CoppeliaSim...")
client = RemoteAPIClient()
sim = client.getObject("sim")
time.sleep(0.5)

left_motor  = sim.getObject("/PioneerP3DX/leftMotor")
right_motor = sim.getObject("/PioneerP3DX/rightMotor")
vision_sensor = sim.getObject("/visionSensor")

print("✅ Connected to robot and vision sensor")


def set_motor_velocities(l, r):
    sim.setJointTargetVelocity(left_motor, float(l))
    sim.setJointTargetVelocity(right_motor, float(r))


def speak(text):
    tts = gTTS(text=text, lang="en")
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    pygame.mixer.music.load(buf)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)


def get_camera_image():
    img, res = sim.getVisionSensorImg(vision_sensor)
    img = np.frombuffer(img, dtype=np.uint8)
    img = img.reshape((res[1], res[0], 3))
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


def detect_red(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = (
        cv2.inRange(hsv, (0,120,70), (10,255,255)) |
        cv2.inRange(hsv, (170,120,70), (180,255,255))
    )

    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None

    c = max(cnts, key=cv2.contourArea)
    if cv2.contourArea(c) < 200:
        return None

    x,y,w,h = cv2.boundingRect(c)
    return (x + w//2, y + h//2)


def detect_robot(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (9,9), 0)

    circles = cv2.HoughCircles(
        blur, cv2.HOUGH_GRADIENT,
        dp=1.2, minDist=50,
        param1=100, param2=30,
        minRadius=15, maxRadius=40
    )

    if circles is None:
        return None

    x,y,r = circles[0][0]
    return (int(x), int(y))


def ai_direction(img):
    _, buf = cv2.imencode(".jpg", img)
    img_b64 = base64.b64encode(buf).decode()

    prompt = """
    You see a top-down image of a robot and a red object.
    Decide the robot's next action.

    Output ONLY ONE WORD:
    LEFT, RIGHT, FORWARD, SEARCH, STOP
    """

    resp = model.generate_content([
        prompt,
        {"mime_type":"image/jpeg", "data":img_b64}
    ])

    return resp.text.strip().upper()

def execute_ai(action):
    if action == "LEFT":
        set_motor_velocities(-1.2,1.2)
    elif action == "RIGHT":
        set_motor_velocities(1.2,-1.2)
    elif action == "FORWARD":
        set_motor_velocities(2,2)
    elif action == "SEARCH":
        set_motor_velocities(-1,1)
    elif action == "STOP":
        set_motor_velocities(0,0)


def go_to_red():
    speak("Navigating to red object")
    lost = 0

    while True:
        img = get_camera_image()
        cv2.imshow("Top-Down View", img)
        cv2.waitKey(1)

        robot = detect_robot(img)
        target = detect_red(img)

        if robot and target:
            lost = 0
            rx, ry = robot
            tx, ty = target

            dx = tx - rx
            dy = ty - ry
            dist = np.hypot(dx, dy)

            if dist < 20:
                set_motor_velocities(0,0)
                speak("Target reached")
                break

            angle = np.arctan2(dy, dx)
            turn = np.clip(angle, -1, 1)

            base = 2.0
            left  = base - turn
            right = base + turn

            set_motor_velocities(left, right)

        else:
            lost += 1
            if lost > 5:
                action = ai_direction(img)
                print("🤖 AI:", action)
                execute_ai(action)
                time.sleep(0.7)
            else:
                set_motor_velocities(-0.8,0.8)

        time.sleep(0.05)


def main():
    speak("System online")
    go_to_red()
    set_motor_velocities(0,0)

if __name__ == "__main__":
    main()
