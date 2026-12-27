"""A small 2D arena that draws overhead images and moves a robot."""

import math

import cv2
import numpy as np

from pioneer.seeker import WHEEL_RADIUS, WHEEL_TRACK


class Arena:
    SIZE = 256
    METRES = 5.0

    def __init__(self, x, y, heading, targets, turn_slip=1.0):
        self.x, self.y, self.heading = x, y, heading
        self.targets = targets
        self.turn_slip = turn_slip
        self.path = [(x, y)]

    def to_pixels(self, x, y):
        scale = self.SIZE / self.METRES
        return x * scale, self.SIZE - y * scale

    def image(self):
        tiles = np.indices((self.SIZE, self.SIZE)) // 26
        shade = np.where(tiles.sum(axis=0) % 2, 200, 175).astype(np.uint8)
        image = cv2.merge([shade, shade, shade])
        for target in self.targets:
            px, py = self.to_pixels(*target)
            cv2.rectangle(image, (int(px) - 3, int(py) - 3), (int(px) + 2, int(py) + 2), (0, 0, 255), -1)
        px, py = self.to_pixels(self.x, self.y)
        box = ((px, py), (26, 20), -math.degrees(self.heading))
        cv2.ellipse(image, box, (90, 90, 200), -1)
        cv2.ellipse(image, ((px, py), (22, 20), -math.degrees(self.heading)), (100, 100, 100), -1)
        return image

    def drive(self, left, right, seconds, dt=0.05):
        for _ in range(max(1, round(seconds / dt))):
            speed = WHEEL_RADIUS * (left + right) / 2
            turn = WHEEL_RADIUS * (right - left) / WHEEL_TRACK * self.turn_slip
            self.heading += turn * dt
            margin = 0.3
            self.x = min(self.METRES - margin, max(margin, self.x + speed * math.cos(self.heading) * dt))
            self.y = min(self.METRES - margin, max(margin, self.y + speed * math.sin(self.heading) * dt))
            self.path.append((self.x, self.y))
