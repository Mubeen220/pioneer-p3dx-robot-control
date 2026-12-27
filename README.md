<h1 align="center">Wave, Talk, Navigate</h1>
<h3 align="center">Four ways to drive a Pioneer P3-DX robot in CoppeliaSim</h3>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776ab">
  <img alt="CoppeliaSim" src="https://img.shields.io/badge/Simulator-CoppeliaSim-c1121f">
  <img alt="MediaPipe" src="https://img.shields.io/badge/Vision-MediaPipe%20%2B%20OpenCV-0f766e">
  <img alt="Gemini" src="https://img.shields.io/badge/LLM-Gemini-7c3aed">
</p>

<p align="center"><img src="media/four_controllers.gif" width="964" alt="Four recordings: hand gestures, spoken commands, Gemini voice control and overhead camera navigation"></p>

One simulated robot, four controllers: show it your fingers, say a word, describe a movement in your own words, or let it look for a target from above.

## Watch the demos

| Controller | How it decides | Video |
| --- | --- | --- |
| [Hand gestures](Gestures/README.md) | MediaPipe counts raised fingers in the webcam image | [Watch, 1:55](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Gestures/hand_gesture_demo.mp4) |
| [Spoken commands](Voice/README.md) | Speech recognition, then whole-word matching | [Watch, 0:55](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Voice/spoken_command_demo.mp4) |
| [Gemini voice control](Language/README.md) | Gemini turns a spoken sentence into two wheel speeds | [Watch, 2:10](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Language/gemini_voice_demo.mp4) |
| [Overhead camera](Navigation/README.md) | OpenCV or Gemini steers toward a red target | [Watch, 2:30](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Navigation/red_target_navigation_demo.mp4) |

The recordings show the original coursework version. The code has been improved since then, as described below.

## How it works

```mermaid
flowchart LR
    H["Webcam"] --> G["Finger count"]
    M["Microphone"] --> S["Speech recognition"]
    S --> K["Word matching"]
    S --> V["Gemini"]
    C["Overhead camera"] --> N["OpenCV or Gemini"]
    G --> J["Shared robot interface"]
    K --> J
    V --> J
    N --> J
    J --> P["Pioneer P3-DX wheels"]
```

All controllers share one [robot interface](pioneer/robot.py). It limits wheel speeds and stops the robot when a program ends or fails.

## Finding a target with only a camera

The overhead camera shows where the robot is, but not which way it faces. The [target seeker](pioneer/seeker.py) drives forward briefly, works out the heading from the movement, then turns toward the nearest red target. Every later move corrects the heading.

<p align="center"><img src="media/navigation_test.png" width="520" alt="Four simulated paths, each ending at a red target"></p>

In a simple 2D test arena, it reached a target in all 48 test runs, with turning errors of up to 25%. **This version has not yet been run in CoppeliaSim.**

## What changed after the recordings

| Problem in the original | Fix |
| --- | --- |
| The camera image was mirrored, so left and right were swapped | The image is flipped when it is read |
| Target and robot size limits did not fit this scene, so OpenCV detected neither | New detection, tested on three frames from the recording |
| Navigation exceeded the free Gemini limit of 5 requests per minute | Requests are spaced 13 seconds apart by default |
| Word parts could trigger a movement, such as "ride" in "bride" | Only whole words count, and "stop" always wins |
| A failed Gemini reply left the robot moving | The robot stops |

## Set up

You need Python 3.12 and [CoppeliaSim](https://www.coppeliarobotics.com/).

```powershell
git clone https://github.com/Mubeen220/pioneer-p3dx-robot-control.git
cd pioneer-p3dx-robot-control
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
```

For the Gemini controllers, copy `.env.example` to `.env` and add your `GEMINI_API_KEY`. You can also change the model there.

Open a scene containing a Pioneer P3-DX, start the simulation, then run **one** controller from the main folder:

```powershell
python -m Gestures.webcam_gesture_control
python -m Voice.spoken_command_control
python -m Language.gemini_voice_control
python -m Navigation.hybrid_target_navigation
python -m Navigation.gemini_target_navigation
```

The navigation controllers need the [included scene](Navigation/overhead_navigation_scene.ttt).

## Run the tests

The tests need neither CoppeliaSim nor an API key.

```powershell
pip install pytest
pytest
```

## Limits

- The recordings are qualitative. Latency, accuracy and success rate in CoppeliaSim have not been measured.
- The navigation recording does not show the robot reaching a target.
- The updated controllers have not been run with CoppeliaSim, a live webcam, a microphone or the Gemini service.

**Muhammad Mubeen Rubbani** · Robotics coursework, M2 MMVAI, Université d'Évry Paris-Saclay
