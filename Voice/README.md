# Voice control

The voice controller calibrates the microphone for ambient noise, then sends short clips to Google speech recognition with the `en-IN` locale. The controller checks the transcript for keywords and a few common transcription variants. It waits up to five seconds for speech and captures up to three seconds per phrase.

| Example | Motion | Left wheel | Right wheel |
| --- | --- | ---: | ---: |
| Forward, ahead, straight | Forward | 2 | 2 |
| Back, reverse | Backward | -2 | -2 |
| Left, turn left | Turn left | -2 | 2 |
| Right, turn right | Turn right | 2 | -2 |
| Stop, halt, wait | Stop | 0 | 0 |
| Exit, quit, close | Stop and exit | 0 | 0 |

## Run the demo

```powershell
python Voice/spoken_command_control.py
```

Speak one command per phrase. The terminal prints the recognized text and selected action. Matching uses substrings in a fixed order. Silence, unrecognized phrases, and recognition errors leave the last wheel command active.

[Controller](spoken_command_control.py) · [Recording, 55 sec](spoken_command_demo.mp4)
