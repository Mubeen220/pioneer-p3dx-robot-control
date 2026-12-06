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

def stop_robot():
    set_motor_velocities(0, 0)


def speak(text):
    tts = gTTS(text=text, lang="en")
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    pygame.mixer.music.load(buf)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.05)


def get_camera_image():
    img, res = sim.getVisionSensorImg(vision_sensor)
    img = np.frombuffer(img, dtype=np.uint8)
    img = img.reshape((res[1], res[0], 3))
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


AI_COOLDOWN = 2.5
last_ai_time = 0

def ai_direction(img):
    global last_ai_time

    now = time.time()
    if now - last_ai_time < AI_COOLDOWN:
        return None

    last_ai_time = now

    _, buf = cv2.imencode(".jpg", img)
    img_b64 = base64.b64encode(buf).decode()

    prompt = """
You see a TOP-DOWN image of a robot and a RED object.
Guide the robot to reach the red object.

Return ONLY ONE WORD:
LEFT
RIGHT
FORWARD
STOP
"""

    try:
        resp = model.generate_content([
            prompt,
            {"mime_type": "image/jpeg", "data": img_b64}
        ])
        return resp.text.strip().upper()
    except Exception as e:
        print("⚠ Gemini error:", e)
        return None


def execute_ai_command(action, duration=2.5):
    print("🤖 Executing:", action)

    if action == "LEFT":
        set_motor_velocities(-1.2, 1.2)
    elif action == "RIGHT":
        set_motor_velocities(1.2, -1.2)
    elif action == "FORWARD":
        set_motor_velocities(2.0, 2.0)
    elif action == "STOP":
        stop_robot()
        return
    else:
        return

    time.sleep(duration)
    stop_robot()


def main():
    speak("System online. AI control activated.")

    print("Press 'q' or ESC to exit.")

    while True:
        img = get_camera_image()
        cv2.imshow("Top-Down AI View", img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            print("🛑 Exit requested")
            break

        action = ai_direction(img)
        if action:
            print("🤖 AI decided:", action)
            execute_ai_command(action, duration=2.5)

        time.sleep(0.05)

    stop_robot()
    cv2.destroyAllWindows()
    speak("System stopped")


if __name__ == "__main__":
    main()
