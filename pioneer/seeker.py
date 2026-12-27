"""Drive to the nearest red target using only the overhead camera."""

import math
from dataclasses import dataclass

from pioneer.vision import find_robot, find_targets

WHEEL_RADIUS = 0.0975
WHEEL_TRACK = 0.331
FORWARD_SPEED = 2.0
TURN_SPEED = 1.2
TURN_RATE = 2 * TURN_SPEED * WHEEL_RADIUS / WHEEL_TRACK


@dataclass
class Step:
    status: str
    left: float = 0.0
    right: float = 0.0
    seconds: float = 0.0


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def angle_between(start, end):
    """Counter-clockwise angle, allowing for image rows that grow downwards."""
    return math.atan2(start[1] - end[1], end[0] - start[0])


class TargetSeeker:
    """Learn the heading from how the robot moves, then turn and drive.

    The camera shows where the robot is but not which way it faces. A short
    forward move reveals the heading, and every later move corrects it.
    """

    def __init__(self):
        self.heading = None
        self.target = None
        self.before_forward = None
        self.pixels_per_second = None
        self.forward_seconds = 0.0

    def step(self, image):
        robot = find_robot(image)
        if robot is None:
            return Step("lost")
        self._choose_target(robot, find_targets(image, robot))
        if self.target is None:
            return Step("lost")

        size = min(image.shape[:2])
        distance = math.dist(robot, self.target)
        if distance < 0.075 * size:
            return Step("arrived")

        if self.before_forward is not None:
            moved = math.dist(self.before_forward, robot)
            if moved < 0.01 * size:
                self.before_forward = None
                self.heading = None
                return self._turn(math.pi / 2, "blocked")
            self.heading = angle_between(self.before_forward, robot)
            self.pixels_per_second = moved / self.forward_seconds
            self.before_forward = None

        if self.heading is None:
            return self._forward(robot, 1.0)

        bearing = angle_between(robot, self.target)
        error = wrap(bearing - self.heading)
        if abs(error) > 0.12:
            self.heading = bearing
            return self._turn(error, "turn")
        speed = self.pixels_per_second or distance
        return self._forward(robot, min(2.0, max(0.6, distance / speed)))

    def _choose_target(self, robot, targets):
        if self.target is None:
            self.target = min(targets, key=lambda t: math.dist(t, robot), default=None)
            return
        nearest = min(targets, key=lambda t: math.dist(t, self.target), default=None)
        if nearest and math.dist(nearest, self.target) < 10:
            self.target = nearest

    def _forward(self, robot, seconds):
        self.before_forward = robot
        self.forward_seconds = seconds
        return Step("forward", FORWARD_SPEED, FORWARD_SPEED, seconds)

    def _turn(self, angle, status):
        speed = math.copysign(TURN_SPEED, angle)
        return Step(status, -speed, speed, abs(angle) / TURN_RATE)
