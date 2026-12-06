# Hand-gesture control

The gesture controller uses a webcam to drive a Pioneer P3-DX in CoppeliaSim. OpenCV mirrors and displays the feed. MediaPipe locates one hand and the controller estimates which fingers are raised from landmark coordinates. A five-frame average smooths each finger state.

| Raised fingers | Motion | Left wheel | Right wheel |
| --- | --- | ---: | ---: |
| 0 | Stop | 0 | 0 |
| 1 | Forward | 2 | 2 |
| 2 | Backward | -2 | -2 |
| 3 | Turn right | 2 | -2 |
| 4–5 | Turn left | -2 | 2 |

## Run the demo

```powershell
python Gestures/webcam_gesture_control.py
```

Show one hand to the webcam. The overlay displays the active command. Losing hand detection sends a stop. Press `q` in the preview to stop and exit. Thumb detection uses a fixed horizontal landmark comparison, so the count can vary with hand orientation.

[Controller](webcam_gesture_control.py) · [Recording, 1 min 55 sec](hand_gesture_demo.mp4)
