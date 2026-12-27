"""Turn speech, finger counts and Gemini replies into wheel speeds."""

import re

from pioneer.robot import clamp_speed

MOTIONS = {
    "stop": (0.0, 0.0),
    "forward": (2.0, 2.0),
    "backward": (-2.0, -2.0),
    "left": (-2.0, 2.0),
    "right": (2.0, -2.0),
}

SPOKEN_WORDS = [
    ("exit", {"exit", "quit", "close", "end"}),
    ("stop", {"stop", "halt", "wait"}),
    ("forward", {"forward", "forwards", "ahead", "straight", "front"}),
    ("backward", {"back", "backward", "backwards", "reverse", "rear"}),
    ("left", {"left"}),
    ("right", {"right"}),
    ("left", {"lift", "lept"}),
    ("right", {"ride", "write", "riot"}),
]

FINGER_MOTIONS = {0: "stop", 1: "forward", 2: "backward", 3: "right", 4: "left", 5: "left"}

GEMINI_ACTIONS = ("LEFT", "RIGHT", "FORWARD", "SEARCH", "STOP")


def match_spoken_command(text):
    """Return the command in a transcript, or None. Exit and stop always win."""
    words = set(re.findall(r"[a-z']+", text.lower()))
    for command, keywords in SPOKEN_WORDS:
        if words & keywords:
            return command
    return None


def finger_motion(count):
    return FINGER_MOTIONS[max(0, min(5, int(count)))]


def parse_wheel_reply(reply):
    """Read `left, right | spoken reply`. Return None if the speeds are unusable."""
    speeds, _, speech = reply.partition("|")
    speeds = speeds.strip().strip("`[]() \n")
    number = r"[-+]?(?:\d+\.?\d*|\.\d+)"
    match = re.fullmatch(rf"({number})\s*,\s*({number})", speeds)
    if not match:
        return None
    left, right = (clamp_speed(value) for value in match.groups())
    return left, right, speech.strip()


def parse_action(reply):
    """Return the single action named in a Gemini reply, or None if unclear."""
    found = {word for word in re.findall(r"[A-Z]+", reply.upper()) if word in GEMINI_ACTIONS}
    return found.pop() if len(found) == 1 else None
