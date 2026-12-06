# Pioneer P3-DX robot control

Four robotics coursework demonstrations use Python and the CoppeliaSim ZeroMQ Remote API to control the two wheels of a simulated Pioneer P3-DX.

| Task | Guide | Controller | Recording |
| --- | --- | --- | --- |
| Hand tracking | [Hand gestures](Gestures/README.md) | [Webcam controller](Gestures/webcam_gesture_control.py) | [Hand tracking](Gestures/hand_gesture_demo.mp4) |
| Spoken commands | [Voice commands](Voice/README.md) | [Keyword controller](Voice/spoken_command_control.py) | [Voice control](Voice/spoken_command_demo.mp4) |
| Natural-language control | [Gemini voice control](Language/README.md) | [Language controller](Language/gemini_voice_control.py) | [Gemini voice control](Language/gemini_voice_demo.mp4) |
| Overhead navigation | [Visual navigation](Navigation/README.md) | [Gemini navigation](Navigation/gemini_target_navigation.py) and [hybrid navigation](Navigation/hybrid_target_navigation.py) | [Red-target navigation](Navigation/red_target_navigation_demo.mp4) |

## Setup

Use Python 3.12 and CoppeliaSim with the ZeroMQ Remote API available. Set up a virtual environment outside this folder and install the dependencies inside that environment.

```powershell
$rasEnvironment = Join-Path $env:LOCALAPPDATA 'PythonEnvironments/pioneer-robotics'
python -m venv $rasEnvironment
& "$rasEnvironment/Scripts/python.exe" -m pip install -r requirements.txt
```

The commands in the task guides assume the repository root is the current directory and that `python` resolves to the environment where the dependencies are installed. In PowerShell, activate it with `& "$rasEnvironment/Scripts/Activate.ps1"` or use the full executable path from setup.

Start CoppeliaSim, load a scene with a Pioneer P3-DX, and start the simulation before launching a controller. All controllers expect the joint paths `/PioneerP3DX/leftMotor` and `/PioneerP3DX/rightMotor`. The navigation controllers also require `/visionSensor` and includes its [CoppeliaSim scene](Navigation/overhead_navigation_scene.ttt). Run one controller at a time because they write to the same joints.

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
