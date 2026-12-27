"""Count raised fingers from MediaPipe hand landmarks."""

FINGER_TIPS = (8, 12, 16, 20)


def raised_fingers(landmarks, side="Right"):
    """Return five flags, thumb first, for an upright hand in a mirrored image."""
    thumb_offset = landmarks[3].x - landmarks[4].x
    thumb = thumb_offset > 0 if side == "Right" else thumb_offset < 0
    fingers = [landmarks[tip].y < landmarks[tip - 2].y for tip in FINGER_TIPS]
    return [int(flag) for flag in (thumb, *fingers)]


def smoothed_count(history):
    """Count fingers that are raised in more than half of the recent frames."""
    return sum(2 * sum(finger) > len(history) for finger in zip(*history, strict=True))
