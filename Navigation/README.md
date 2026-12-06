# Red-target navigation

Visual navigation uses an overhead CoppeliaSim vision sensor to steer the Pioneer P3-DX toward a red target. Open [the included scene](overhead_navigation_scene.ttt) and start the simulation. The expected sensor path is `/visionSensor`. Set `GEMINI_API_KEY` before starting either variant.

| Variant | How it steers | How it stops |
| --- | --- | --- |
| [Gemini navigation](gemini_target_navigation.py) | Sends a JPEG from the overhead camera to Gemini 2.5 Flash. Accepts LEFT, RIGHT, FORWARD, or STOP. Turns use opposing wheel speeds of 1.2 and forward uses 2.0 on both wheels. | Each movement lasts 2.5 seconds before the wheels stop. An AI STOP halts the wheels for that decision. Press `q` or Escape to end the loop. |
| [Hybrid navigation](hybrid_target_navigation.py) | Uses HSV segmentation to find the red target and Hough circles to find the robot. It rotates to search when a detection is missing and calls Gemini after five missed iterations. | Stops when the centers are less than 20 pixels apart. If needed, stop the simulation and interrupt the script from its terminal. |

## Run the main demo

```powershell
python Navigation/gemini_target_navigation.py
```

The controller displays the overhead image in OpenCV. Gemini supplies the direction, and the code applies a timed movement. The main version relies on Gemini to judge when to stop and continues polling after STOP.

## Run the experimental variant

```powershell
python Navigation/hybrid_target_navigation.py
```

The hybrid controller measures the target angle against the image axis. Its steering calculation has no estimate of the robot's actual heading, which can affect convergence.

[Scene](overhead_navigation_scene.ttt) · [Recording, 2 min 42 sec](red_target_navigation_demo.mp4)
