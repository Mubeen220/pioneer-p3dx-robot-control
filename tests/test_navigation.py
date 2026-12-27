import math
from pathlib import Path

import cv2
import numpy as np
import pytest
from arena import Arena

from pioneer.seeker import TargetSeeker
from pioneer.vision import decode_sensor_image, find_robot, find_targets

FRAMES = Path(__file__).parent / "frames"
STARTS = [(1.0, 1.0), (4.0, 1.2), (2.5, 4.2), (0.4, 2.5)]
HEADINGS = [0, 1.5, 3.0, -1.5]


def run(arena, limit=60):
    seeker = TargetSeeker()
    for _ in range(limit):
        step = seeker.step(arena.image())
        if step.status in ("arrived", "lost"):
            return step.status
        arena.drive(step.left, step.right, step.seconds)
    return "timeout"


@pytest.mark.parametrize("start", STARTS)
@pytest.mark.parametrize("heading", HEADINGS)
@pytest.mark.parametrize("slip", [0.75, 1.0, 1.25])
def test_robot_reaches_a_target(start, heading, slip):
    arena = Arena(*start, heading, [(3.6, 2.8), (1.6, 3.4), (2.6, 1.9)], slip)
    assert run(arena) == "arrived"
    assert min(math.dist((arena.x, arena.y), target) for target in arena.targets) < 0.45


def test_no_target_is_reported_as_lost():
    assert run(Arena(2, 2, 0, [])) == "lost"


@pytest.mark.parametrize("name, robot", [("a", (191, 150)), ("b", (211, 154)), ("c", (209, 194))])
def test_detection_on_recorded_camera_frames(name, robot):
    image = cv2.imread(str(FRAMES / f"{name}.png"))
    found = find_robot(image)
    assert math.dist(found, robot) < 5
    targets = sorted(find_targets(image, found))
    assert len(targets) == 3
    for target, expected in zip(targets, [(73, 146), (133, 92), (182, 198)], strict=True):
        assert math.dist(target, expected) < 4


def test_sensor_rows_are_flipped():
    raw = np.zeros((4, 6, 3), np.uint8)
    raw[0, 5] = (255, 0, 0)
    image = decode_sensor_image(raw.tobytes(), (6, 4))
    assert tuple(image[3, 5]) == (0, 0, 255)
