# Red-target navigation

![Overhead camera view beside the moving robot](red_target_navigation_preview.gif)

Open the [included scene](overhead_navigation_scene.ttt) and start the simulation first. Both controllers read the camera at `/visionSensor`.

| | Hybrid | Gemini only |
| --- | --- | --- |
| Steering | OpenCV finds the robot and target, and learns the heading from movement | Gemini picks LEFT, RIGHT, FORWARD or STOP from the image |
| Gemini key | Optional, used only if detection keeps failing | Required |
| Stops when | The robot is within about 0.4 m of the target | Gemini replies STOP |

```powershell
python -m Navigation.hybrid_target_navigation
python -m Navigation.gemini_target_navigation
```

Press `q` or Escape in the camera window to exit.

The recording shows the original Gemini version. Its camera image was mirrored and it often hit the request limit, and it does not show the robot reaching a target.

[Hybrid code](hybrid_target_navigation.py) · [Gemini code](gemini_target_navigation.py) · [Video, 2:42](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Navigation/red_target_navigation_demo.mp4)
