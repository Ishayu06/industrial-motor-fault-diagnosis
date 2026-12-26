# Virtual DC Motor Model

from . import parameters as p
from . import physics

class DCMotor:

    def __init__(self):
        #Initial Motor Conditions

        self.current = 0.0
        self.angular_velocity = 0.0
        self.temperature = p.AMBIENT_TEMPERATURE
        self.time = 0

    def update(self,voltage,load_torque, additional_heat_power = 0.0):
        dt = p.TIME_STEP

        #Calculate rates of change
        di_dt = physics.electrical_derivative(
            voltage,
            self.current,
            self.angular_velocity
        )

        domega_dt = physics.mechanical_derivative(
            self.current,
            self.angular_velocity,
            load_torque
        )

        dT_dt = physics.thermal_derivative(
            self.current,
            self.temperature,
            additional_heat_power
        )

        # Update motor conditions using Euler Integeration

        self.current += di_dt * dt
        self.angular_velocity += domega_dt * dt
        # Prevent the forward-only motor model from rotating backwards
        if self.angular_velocity < 0:
            self.angular_velocity = 0.0
        self.temperature += dT_dt * dt

        # Update simulation time 

        self.time += dt

    def get_rpm(self):
        rpm = self.angular_velocity * 60 / (2 * 3.14159)
        return rpm