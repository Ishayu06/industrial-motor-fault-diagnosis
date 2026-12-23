import numpy as np
import matplotlib.pyplot as plt

from simulation.motor_model.motor import DCMotor
from simulation.motor_model import parameters as p
from simulation.motor_model.vibration import VibrationModel
from simulation.fault_scenarios.mechanical_faults import inject_imbalance,clear_imbalance
from simulation.fault_scenarios.vibration_detection import VibrationDetector

# Create the virtual motor
motor = DCMotor()
vibration = VibrationModel()
vibration_detector = VibrationDetector(p.TIME_STEP)
last_printed_status = "NORMAL"

# Motor protection system
motor_enabled = True
fault_latched = False
reset_requested = False
motor_ready = False
reset_denied_printed = False
RESET_REQUEST_TIME = 5.0
start_requested = False
START_REQUEST_TIME = 6.0
REPAIR_TIME = 4.5
repair_completed = False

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

FAULT_INJECTION_TIME = 3.0
fault_injected = False

for step in range(number_of_steps):
    #Update motor condition
    if motor_enabled:
        motor.update(voltage, load_torque)
    else:
        motor.update(0.0, load_torque)

    if motor.time >= FAULT_INJECTION_TIME and not fault_injected:
        inject_imbalance(vibration)
        fault_injected = True
        print("MECHANICAL IMBALANCE INJECTED!")

    acceleration = vibration.update(
        motor.angular_velocity,
        p.TIME_STEP
    )
    vibration_rms, vibration_status = vibration_detector.update(acceleration)

    # Simulate mechanical repair
    if (
        motor.time >= REPAIR_TIME
        and fault_latched
        and not repair_completed
    ):
        clear_imbalance(vibration)
        repair_completed = True
        print("\nMECHANICAL IMBALANCE REPAIRED.")

    # Operation Reset

    if ( 
        motor.time >= RESET_REQUEST_TIME
        and fault_latched
        and not reset_requested
    ):
        reset_requested = True
        print("\nOPERATOR REQUESTED FAULT RESET")

    # Manual Fault Reset

    if fault_latched and reset_requested:
        if motor.get_rpm() < 1.0 and vibration_rms < 1.5:
            fault_latched = False
            motor_ready = True
            reset_requested = False

            print("\nFAULT RESET SUCCESSFUL.")
            print("Motor is READY. Awaiting START command.")
        elif not reset_denied_printed:
            print("RESET PENDING : Motor conditions are not safe yet.")
            reset_denied_printed = True

    # FAULT STATUS DISPLAY

    if not fault_latched and vibration_status != last_printed_status:
        print(
            f"Time : {motor.time :.2f}s |"
            f"Vibration RMS: {vibration_rms:.3f} m/s² | "
            f"Status: {vibration_status}"
        )
        last_printed_status = vibration_status

    # CRITICAL FAULT PROTECTION

    if vibration_status == "CRITICAL" and not fault_latched:
        motor_enabled = False
        fault_latched = True

    # ==========================================
    # OPERATOR START REQUEST
    # ==========================================

    if (
        motor.time >= START_REQUEST_TIME
        and motor_ready
        and not motor_enabled
        and not fault_latched
        and not start_requested
    ):
        start_requested = True

        motor_enabled = True
        motor_ready = False

        print("\nOPERATOR REQUESTED MOTOR START.")
        print("MOTOR RESTARTED SUCCESSFULLY.")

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

# Steady-state vibration comparison

healthy_vibration = [
    value for t, value in zip(time_data, vibration_data)
    if 2.0 <= t < FAULT_INJECTION_TIME
]

faulty_vibration = [
    value for t, value in zip(time_data, vibration_data)
    if t >= FAULT_INJECTION_TIME + 0.5
]

healthy_rms = np.sqrt(np.mean(np.square(healthy_vibration)))
faulty_rms = np.sqrt(np.mean(np.square(faulty_vibration)))

print("\n========== STEADY-STATE VIBRATION ANALYSIS ==========")
print(f"Healthy RMS: {healthy_rms:.4f} m/s²")
print(f"Faulty RMS: {faulty_rms:.4f} m/s²")
print(f"RMS Increase: {faulty_rms / healthy_rms:.2f}x")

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
