# Spoken commands

![Recognized words beside the moving robot](spoken_command_preview.gif)

Google speech recognition (`en-IN`) turns short clips into text. The controller then looks for whole words.

| Say | Motion | Left wheel | Right wheel |
| --- | --- | ---: | ---: |
| forward, ahead, straight, front | Forward | 2 | 2 |
| back, backward, reverse, rear | Backward | -2 | -2 |
| left | Turn left | -2 | 2 |
| right | Turn right | 2 | -2 |
| stop, halt, wait | Stop | 0 | 0 |
| exit, quit, close, end | Stop and exit | 0 | 0 |

Common mishearings such as "write" for "right" also work. "Exit" and "stop" win over any other word.

```powershell
python -m Voice.spoken_command_control
```

The robot keeps its last motion during silence or unclear speech, and stops if the speech service fails.

[Code](spoken_command_control.py) · [Video, 0:55](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Voice/spoken_command_demo.mp4)
