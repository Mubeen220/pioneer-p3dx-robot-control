import os
import time
import google.generativeai as genai
import speech_recognition as sr
from gtts import gTTS
import pygame
import io
from dotenv import load_dotenv
from coppeliasim_zmqremoteapi_client import RemoteAPIClient


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("❌ ERROR: Gemini API key not found.")
    exit()

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')
chat = model.start_chat(history=[])

pygame.mixer.init()


print("🔌 Connecting to CoppeliaSim...")
client = RemoteAPIClient()
sim = client.getObject('sim')
left_motor = sim.getObject('/PioneerP3DX/leftMotor')
right_motor = sim.getObject('/PioneerP3DX/rightMotor')
print("✅ Connected to CoppeliaSim!")

def set_motor_velocities(left, right):
    sim.setJointTargetVelocity(left_motor, float(left))
    sim.setJointTargetVelocity(right_motor, float(right))
    print(f"⚙️ Motors set to: L={left}, R={right}")


def speak(text):
    try:
        tts = gTTS(text=text, lang='en')
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        pygame.mixer.music.load(buf)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
    except Exception as e:
        print(f"TTS Error: {e}")


def listen():
    r = sr.Recognizer()
    with sr.Microphone() as src:
        print("\n🎤 Listening...")
        r.adjust_for_ambient_noise(src)
        try:
            audio = r.listen(src, timeout=5, phrase_time_limit=10)
            text = r.recognize_google(audio)
            print(f"🗣 You said: {text}")
            return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            print("⚠ Could not understand.")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None


def process_dynamic_command(user_text):


    logic_prompt = f"""
    You are the navigation system for a Pioneer P3DX robot (differential drive).
    The user said: "{user_text}"

    Your task is to determine the velocity for the LEFT motor and the RIGHT motor to fulfill this request.
    - Positive number = Forward
    - Negative number = Backward
    - Left Motor < Right Motor = Turn Left
    - Left Motor > Right Motor = Turn Right
    - Max safe speed is 5.0.
    - Low speed is around 0.5.
    - If the user asks to stop, return 0, 0.

    Output format: ONLY two numbers separated by a comma. Do not write any text.
    Example: 2.0, 2.0
    Example: -1.5, 1.5
    """

    try:

        response = chat.send_message(logic_prompt).text.strip()
        print(f"🤖 AI Calculated Velocities: {response}")


        clean_response = response.replace("`", "").replace("[", "").replace("]", "")


        parts = clean_response.split(',')
        if len(parts) >= 2:
            left_vel = float(parts[0])
            right_vel = float(parts[1])
            set_motor_velocities(left_vel, right_vel)
        else:
            print("⚠ AI output format error, stopping robot.")
            set_motor_velocities(0, 0)

    except Exception as e:
        print(f"❌ Error processing command: {e}")


    reply_prompt = f"The user said: '{user_text}'. You just executed the movement. Give a very short, cool robot response confirming the action."
    verbal_reply = chat.send_message(reply_prompt).text
    speak(verbal_reply)


def main():
    speak("System Online. I am ready to follow your commands.")

    while True:
        text = listen()
        if not text:
            continue

        if any(w in text.lower() for w in ["quit", "exit", "shut down"]):
            speak("Shutting down systems.")
            set_motor_velocities(0, 0)
            break

        process_dynamic_command(text)

if __name__ == "__main__":
    main()
