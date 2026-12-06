# Gemini voice control

The Gemini voice controller transcribes microphone input with Google speech recognition. Gemini 2.5 Flash interprets the transcript and returns two comma-separated wheel velocities. The script parses those numbers and writes them to the simulator. A second Gemini request generates a spoken acknowledgement, which gTTS synthesizes and Pygame plays.

## Run the demo

Set `GEMINI_API_KEY` using the root setup instructions. Use a microphone and an audio output device.

```powershell
python Language/gemini_voice_control.py
```

Try “move forward slowly,” “turn left,” or “stop.” Say “quit,” “exit,” or “shut down” to stop and exit.

The prompt requests speeds within 5.0, and the script applies the parsed velocities directly. A parsing or service error can leave the previous velocity active. The spoken reply is generated independently of whether the simulator accepted the wheel command.

## Check the configuration

```powershell
python Language/check_gemini_config.py
```

This checks whether an API key was loaded and constructs a client using the `google-genai` SDK. The controller uses `google-generativeai`. The diagnostic makes no API request.

[Controller](gemini_voice_control.py) · [Configuration check](check_gemini_config.py) · [Recording, 2 min 31 sec](gemini_voice_demo.mp4)
