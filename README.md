# Pioneer P3-DX robot control in CoppeliaSim

Four demonstrations show how a simulated Pioneer P3-DX responds to hand gestures, keyword-based speech, flexible voice requests, and an overhead camera. They share the same differential-drive interface in CoppeliaSim, so you can compare how MediaPipe, speech recognition, and Gemini turn different inputs into wheel commands.

[![Pioneer P3-DX moving among red targets in the overhead CoppeliaSim view](Navigation/red_target_navigation_preview.gif)](Navigation/red_target_navigation_demo.mp4)

**What you can see.** The inset shows the overhead camera feed while the main simulator view shows the Pioneer changing position along the left side of the arena. Multiple red objects remain visible. This excerpt shows motion during navigation, but does not confirm that the robot reached a target.

[Full red-target navigation demo](Navigation/red_target_navigation_demo.mp4) ? [CoppeliaSim scene](Navigation/overhead_navigation_scene.ttt)

## Controllers and demos

| Control method | What the robot does | Guide | Recording |
| --- | --- | --- | --- |
| Hand gesture recognition | Drives and turns based on the number of fingers detected by MediaPipe in a webcam feed. | [Webcam gesture control](Gestures/README.md) | [Hand gesture demo](Gestures/hand_gesture_demo.mp4) |
| Speech recognition | Responds to spoken movement commands through Google speech-to-text and keyword matching. | [Spoken command control](Voice/README.md) | [Voice control demo](Voice/spoken_command_demo.mp4) |
| Gemini voice control | Interprets natural-language instructions as wheel speeds and responds with synthesized speech. | [Gemini voice control](Language/README.md) | [Gemini voice demo](Language/gemini_voice_demo.mp4) |
| Vision-based navigation | Approaches a red target in an overhead camera view. Try either Gemini-directed motion or OpenCV detection with Gemini as a fallback. | [Red-target navigation](Navigation/README.md) | [Navigation demo](Navigation/red_target_navigation_demo.mp4) |

### Webcam hand gestures

MediaPipe tracks one hand in the mirrored webcam image. The controller smooths each finger state over five frames, then converts the finger count into a direction.

[![Webcam hand landmarks and the Pioneer P3-DX moving in the simulator](Gestures/hand_gesture_preview.gif)](Gestures/hand_gesture_demo.mp4)

**What you can see.** The webcam overlay changes from ?Turn Right? to ?Stop? when the hand closes. In the maze view, the Pioneer turns and then holds its position near the end of the clip.

```mermaid
flowchart LR
    A["Webcam frame"] --> B["MediaPipe hand landmarks"]
    B --> C["Count raised fingers over five frames"]
    C --> D["Map count to movement"]
    B -->|No hand detected| E["Stop"]
    D --> F["Set wheel speeds in CoppeliaSim"]
    E --> F
```

[Gesture mapping and setup](Gestures/README.md)

### Spoken commands

Google speech recognition transcribes short microphone clips. A keyword table maps phrases such as ?forward? and ?turn left? to fixed wheel speeds.

[![Speech-recognition terminal beside the robot moving in the maze](Voice/spoken_command_preview.gif)](Voice/spoken_command_demo.mp4)

**What you can see.** The terminal logs ?forward,? ?backward,? and ?stop? while the robot changes position in the maze. Open the full MP4 to hear what was spoken.

```mermaid
flowchart LR
    A["Microphone"] --> B["Google speech recognition"]
    B --> C["Match a command keyword"]
    C --> D["Select fixed wheel speeds"]
    D --> E["Set wheel speeds in CoppeliaSim"]
```

[Supported commands and setup](Voice/README.md)

### Gemini voice control

Gemini interprets the transcript as left and right wheel speeds. A second request generates an acknowledgement, which gTTS turns into speech.

[![Gemini voice-control console and Pioneer P3-DX moving across the arena](Language/gemini_voice_preview.gif)](Language/gemini_voice_demo.mp4)

**What you can see.** The console prints pairs of Gemini-generated wheel speeds while the Pioneer changes heading and moves across the arena. Open the full MP4 for the spoken requests and replies.

```mermaid
flowchart LR
    A["Microphone"] --> B["Google speech recognition"]
    B --> C["Gemini returns two wheel speeds"]
    C --> D["Parse and apply speeds in CoppeliaSim"]
    D --> E["Gemini writes an acknowledgement"]
    E --> F["gTTS and Pygame play the reply"]
```

[Gemini configuration and setup](Language/README.md)

### Overhead-camera navigation

The main controller sends an overhead vision-sensor frame to Gemini, applies a direction for up to 2.5 seconds, then stops the wheels and captures another frame. The experimental hybrid controller uses OpenCV to locate the red object and the robot, and calls Gemini when those detections are repeatedly missing.

```mermaid
flowchart LR
    A["Overhead CoppeliaSim image"] --> B["Choose controller"]
    B -->|Gemini| C["Classify next direction from the image"]
    C --> D["Apply timed motion and stop"]
    B -->|Hybrid| E["Detect red object and robot with OpenCV"]
    E -->|Both visible| F["Steer by pixel offset or stop near target"]
    E -->|Repeated detection loss| G["Ask Gemini for a fallback action"]
    G --> H["Apply fallback wheel command"]
    D --> A
    F -->|Continue| A
    H --> A
```

[Watch the navigation preview again](#pioneer-p3-dx-robot-control-in-coppeliasim) ? [Navigation variants and scene setup](Navigation/README.md)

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
