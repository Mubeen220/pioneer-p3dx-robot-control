# Hand-gesture control

![Hand landmarks beside the moving robot](hand_gesture_preview.gif)

MediaPipe finds one hand in the mirrored webcam image. A finger counts as raised when it is up in most of the last five frames.

| Raised fingers | Motion | Left wheel | Right wheel |
| --- | --- | ---: | ---: |
| 0, or no hand | Stop | 0 | 0 |
| 1 | Forward | 2 | 2 |
| 2 | Backward | -2 | -2 |
| 3 | Turn right | 2 | -2 |
| 4 or 5 | Turn left | -2 | 2 |

```powershell
python -m Gestures.webcam_gesture_control
```

Hold your hand upright with the palm facing the camera. Press `q` to exit.

[Code](webcam_gesture_control.py) · [Video, 1:55](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Gestures/hand_gesture_demo.mp4)
