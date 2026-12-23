# MOTOR VIBRATION MODEL

import math

class VibrationModel:

    def __init__(self,eccentric_mass = 0.001):

        # Rotor imbalance parameters
        self.eccentric_mass = eccentric_mass
        self.eccentric_radius = 0.01

        # Effective vibrating mass
        self.effective_mass = 0.5

        # Rotor angular position
        self.angle = 0.0

    def update(self,angular_velocity,dt):
        #Update rotor angular position
        self.angle += angular_velocity * dt

        #Calculate force caused by rotor imbalance

        imbalance_force = (
            self.eccentric_mass *
            self.eccentric_radius *
            (angular_velocity ** 2) *
            math.sin(self.angle)
        )

        # Calculate resulting accelaration
        accelaration = imbalance_force/self.effective_mass

        return accelaration