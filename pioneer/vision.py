"""Find the robot and the red targets in the overhead camera image."""

import cv2
import numpy as np


def decode_sensor_image(data, resolution):
    """CoppeliaSim sends the bottom row first, so flip it or left and right swap."""
    width, height = resolution
    rgb = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 3))
    return cv2.cvtColor(cv2.flip(rgb, 0), cv2.COLOR_RGB2BGR)


def _regions(mask):
    count, _, stats, centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    return [(stats[i], tuple(centers[i])) for i in range(1, count)]


def find_robot(image):
    """Return the robot's center in pixels, or None."""
    size = min(image.shape[:2])
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    dark_grey = cv2.inRange(hsv, (0, 0, 40), (180, 60, 125))
    dark_grey = cv2.morphologyEx(dark_grey, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    best = None
    for stats, center in _regions(dark_grey):
        _, _, width, height, area = stats
        compact = area > 0.4 * width * height and max(width, height) < 2.5 * min(width, height)
        if compact and 0.03 * size < max(width, height) < 0.25 * size:
            if best is None or area > best[0]:
                best = (area, center)
    return best[1] if best else None


def find_targets(image, robot=None):
    """Return centers of bright red objects, ignoring the red trim on the robot."""
    size = min(image.shape[:2])
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    red = cv2.inRange(hsv, (0, 170, 150), (10, 255, 255)) | cv2.inRange(hsv, (170, 170, 150), (180, 255, 255))
    targets = []
    for stats, center in _regions(red):
        if stats[4] < 6e-5 * size * size:
            continue
        if robot and np.hypot(center[0] - robot[0], center[1] - robot[1]) < 0.06 * size:
            continue
        targets.append(center)
    return targets
