# Gemini voice control

![Gemini wheel speeds beside the moving robot](gemini_voice_preview.gif)

Say a movement in your own words, such as "make a slow circle". Gemini replies with two wheel speeds and a short confirmation, which is read aloud. One request does both, which saves quota.

```powershell
python -m Language.gemini_voice_control
```

Say "quit", "exit" or "shut down" to finish. Speeds are limited to 5.0. The robot stops if the reply is unusable or a service fails.

To check your key first, run this. It sends one small request:

```powershell
python -m Language.check_gemini_config
```

[Code](gemini_voice_control.py) · [Video, 2:10](https://cdn.jsdelivr.net/gh/Mubeen220/pioneer-p3dx-robot-control@main/Language/gemini_voice_demo.mp4)
