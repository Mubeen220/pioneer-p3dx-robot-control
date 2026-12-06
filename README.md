# Pioneer P3-DX robot control in CoppeliaSim

Control a simulated Pioneer P3-DX differential-drive robot with webcam hand gestures, spoken commands, or overhead-camera navigation. The Python controllers use MediaPipe, OpenCV, Google speech recognition, and Google Gemini to translate those inputs into wheel commands through the CoppeliaSim ZeroMQ Remote API.

**[Watch the red-target navigation demo](Navigation/red_target_navigation_demo.mp4)** ? [Open the CoppeliaSim scene](Navigation/overhead_navigation_scene.ttt)

## Controllers and demos

| Control method | What the robot does | Guide | Recording |
| --- | --- | --- | --- |
| Hand gesture recognition | Drives and turns based on the number of fingers detected by MediaPipe in a webcam feed. | [Webcam gesture control](Gestures/README.md) | [Hand gesture demo](Gestures/hand_gesture_demo.mp4) |
| Speech recognition | Responds to spoken movement commands through Google speech-to-text and keyword matching. | [Spoken command control](Voice/README.md) | [Voice control demo](Voice/spoken_command_demo.mp4) |
| Gemini voice control | Interprets natural-language instructions as wheel speeds and responds with synthesized speech. | [Gemini voice control](Language/README.md) | [Gemini voice demo](Language/gemini_voice_demo.mp4) |
| Vision-based navigation | Approaches a red target in an overhead camera view. Try either Gemini-directed motion or OpenCV detection with Gemini as a fallback. | [Red-target navigation](Navigation/README.md) | [Navigation demo](Navigation/red_target_navigation_demo.mp4) |

## Setup

Use Python 3.12 and CoppeliaSim with the ZeroMQ Remote API available. Set up a virtual environment outside this folder and install the dependencies inside that environment.

```powershell
$rasEnvironment = Join-Path $env:LOCALAPPDATA 'PythonEnvironments/pioneer-robotics'
python -m venv $rasEnvironment
& "$rasEnvironment/Scripts/python.exe" -m pip install -r requirements.txt
```

The commands in the task guides assume the repository root is the current directory and that `python` resolves to the environment where the dependencies are installed. In PowerShell, activate it with `& "$rasEnvironment/Scripts/Activate.ps1"` or use the full executable path from setup.

Start CoppeliaSim, load a scene with a Pioneer P3-DX, and start the simulation before launching a controller. All controllers expect the joint paths `/PioneerP3DX/leftMotor` and `/PioneerP3DX/rightMotor`. For navigation, load the [included CoppeliaSim scene](Navigation/overhead_navigation_scene.ttt). The navigation controllers also look up `/visionSensor`. Run one controller at a time because they write to the same joints.

Gemini voice control and visual navigation use Gemini 2.5 Flash. Copy `.env.example` into the directory of the task you want to run and set `GEMINI_API_KEY` in the copy, or set it in the shell environment. The voice and text-to-speech services also require internet access. Hand tracking requires a webcam. Both voice demos require a microphone.

The four full recordings are stored with Git LFS. Install Git LFS before cloning, or run `git lfs pull` if a checkout contains only pointer files.

## Project structure

```text
Pioneer Robotics/
├── Gestures/
├── Voice/
├── Language/
├── Navigation/
├── .env.example
├── .gitattributes
├── .gitignore
├── README.md
├── requirements.txt
└── worklog.md
```

The source was carried over from the coursework. The guides document behavior and limitations observed in the code. Dependency installation, simulator runs, and live service calls have not been validated in this workspace.
