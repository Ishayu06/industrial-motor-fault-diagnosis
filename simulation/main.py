import numpy as np
import matplotlib.pyplot as plt

from simulation.motor_model.motor import DCMotor
from simulation.motor_model import parameters as p
from simulation.motor_model.vibration import VibrationModel

# Create the virtual motor
motor = DCMotor()
vibration = VibrationModel()

# Simulation conditions
voltage = p.SUPPLY_VOLTAGE
load_torque = 0.0

# Storage for simulation results
time_data = []
current_data = []
rpm_data = []
temperature_data = []
vibration_data = []

# Running the simulation

number_of_steps = int(p.SIMULATION_DURATION/p.TIME_STEP)

for step in range(number_of_steps):
    #Update motor condition
    motor.update(voltage,load_torque)
    acceleration = vibration.update(
        motor.angular_velocity,
        p.TIME_STEP
    )

    #Record simulation data
    time_data.append(motor.time)
    current_data.append(motor.current)
    rpm_data.append(motor.get_rpm())
    temperature_data.append(motor.temperature)
    vibration_data.append(acceleration)

# ==========================================
# SIMULATION SUMMARY
# ==========================================

print("\n========== MOTOR SIMULATION RESULTS ==========")

print(f"Final Motor Current: {current_data[-1]:.3f} A")

print(f"Maximum Motor Current: {max(current_data):.3f} A")

print(f"Applied Load Torque: {load_torque:.3f} Nm")

print(f"Final Motor Speed: {rpm_data[-1]:.2f} RPM")

print(f"Final Motor Temperature: {temperature_data[-1]:.3f} °C")

# Vibration analysis

vibration_peak = max(abs(value) for value in vibration_data)

vibration_rms = np.sqrt(
    np.mean(np.square(vibration_data))
)

print(f"Peak Vibration: {vibration_peak:.4f} m/s²")
print(f"RMS Vibration: {vibration_rms:.4f} m/s²")

print("==============================================")

# Visualise simulation results

plt.figure(figsize=(12,12))

# 1. Motor Current

plt.subplot(4,1,1)
plt.plot(time_data,current_data)
plt.title("Motor Current v/s Time")
plt.ylabel("Current (A)")
plt.grid(True)

# 2. Motor RPM

plt.subplot (4,1,2)
plt.plot(time_data, rpm_data)
plt.title("Motor speed v/s time")
plt.ylabel("Speed(RPM)")
plt.grid(True)

# 3. Motor temperature

plt.subplot(4,1,3)
plt.plot(time_data,temperature_data)
plt.title("Motor temperature v/s time")

plt.ylabel("Temperature (°C)")
plt.grid(True)



# 4. Motor Vibration
plt.subplot(4,1,4)
plt.plot(time_data, vibration_data)
plt.title("Motor Vibration v/s Time")
plt.xlabel("Time (seconds)")
plt.ylabel("Acceleration (m/s²)")
plt.grid(True)

plt.tight_layout()
plt.show()
