from types import SimpleNamespace

import pytest

from pioneer.commands import finger_motion, match_spoken_command, parse_action, parse_wheel_reply
from pioneer.gemini import RateLimit
from pioneer.gestures import raised_fingers, smoothed_count
from pioneer.robot import Pioneer


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Forward", "forward"),
        ("come back", "backward"),
        ("write towards right", "right"),
        ("towards left", "left"),
        ("stop going forward", "stop"),
        ("exit", "exit"),
        ("bright spider", None),
        ("send a letter", None),
        ("", None),
    ],
)
def test_spoken_commands(text, expected):
    assert match_spoken_command(text) == expected


@pytest.mark.parametrize(
    "reply, expected",
    [
        ("2.0, 2.0 | Moving", (2, 2, "Moving")),
        ("`-1.5, 1.5`", (-1.5, 1.5, "")),
        ("50, -50 | Fast", (5, -5, "Fast")),
        ("I cannot do that", None),
        ("nan, 1", None),
        ("1, 2, 3", None),
    ],
)
def test_wheel_replies(reply, expected):
    assert parse_wheel_reply(reply) == expected


def test_actions():
    assert parse_action(" left.\n") == "LEFT"
    assert parse_action("LEFT or RIGHT") is None
    assert parse_action("no idea") is None


def hand(thumb_x, raised):
    points = [SimpleNamespace(x=0.5, y=0.5) for _ in range(21)]
    points[4].x = thumb_x
    for tip, up in zip((8, 12, 16, 20), raised, strict=True):
        points[tip].y = 0.2 if up else 0.8
    return points


def test_fingers():
    assert raised_fingers(hand(0.6, [1, 0, 0, 0]), "Right") == [0, 1, 0, 0, 0]
    assert raised_fingers(hand(0.6, [1, 1, 1, 1]), "Left") == [1, 1, 1, 1, 1]
    assert smoothed_count([[0, 1, 0, 0, 0]] * 3 + [[1, 1, 1, 1, 1]] * 2) == 1
    assert [finger_motion(n) for n in range(6)] == [
        "stop",
        "forward",
        "backward",
        "right",
        "left",
        "left",
    ]


def test_rate_limit():
    now = [0.0]
    limit = RateLimit(13, clock=lambda: now[0])
    assert limit.ready() and not limit.ready()
    now[0] = 13.0
    assert limit.ready()


class FakeSim:
    def __init__(self):
        self.speeds = {}
        self.time = 0.0

    def getObject(self, path):
        return path

    def setJointTargetVelocity(self, joint, speed):
        self.speeds[joint] = speed

    def getSimulationTime(self):
        self.time += 0.5
        return self.time


def test_robot_clamps_and_stops_after_an_error():
    sim = FakeSim()
    with pytest.raises(ValueError):
        with Pioneer(sim) as robot:
            robot.drive(99, -99)
            assert sorted(sim.speeds.values()) == [-5, 5]
            raise ValueError
    assert set(sim.speeds.values()) == {0}


def test_timed_drive_ends_stopped():
    sim = FakeSim()
    Pioneer(sim).drive_for(2, 2, 1)
    assert set(sim.speeds.values()) == {0}
