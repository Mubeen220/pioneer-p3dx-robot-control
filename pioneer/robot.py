"""Connection to the Pioneer P3-DX in CoppeliaSim."""

import time

MAX_WHEEL_SPEED = 5.0


def clamp_speed(value, limit=MAX_WHEEL_SPEED):
    return max(-limit, min(limit, float(value)))


class Pioneer:
    """Wheel control that always stops the robot when the `with` block ends."""

    def __init__(self, sim=None):
        if sim is None:
            from coppeliasim_zmqremoteapi_client import RemoteAPIClient

            print("Connecting to CoppeliaSim...")
            sim = RemoteAPIClient().getObject("sim")
        self.sim = sim
        self.left_motor = sim.getObject("/PioneerP3DX/leftMotor")
        self.right_motor = sim.getObject("/PioneerP3DX/rightMotor")
        print("Connected to the Pioneer P3-DX.")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.stop()

    def drive(self, left, right):
        self.sim.setJointTargetVelocity(self.left_motor, clamp_speed(left))
        self.sim.setJointTargetVelocity(self.right_motor, clamp_speed(right))

    def stop(self):
        self.drive(0, 0)

    def drive_for(self, left, right, seconds, wall_limit=30.0):
        """Drive for a time measured on the simulation clock, then stop."""
        self.drive(left, right)
        try:
            end = self.sim.getSimulationTime() + seconds
            deadline = time.monotonic() + wall_limit
            while self.sim.getSimulationTime() < end:
                if time.monotonic() > deadline:
                    raise RuntimeError("Simulation time is not advancing. Is it running?")
                time.sleep(0.01)
        finally:
            self.stop()
