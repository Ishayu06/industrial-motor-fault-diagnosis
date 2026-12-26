import numpy as np
import matplotlib.pyplot as plt

from simulation.motor_model.motor import DCMotor
from simulation.motor_model import parameters as p
from simulation.motor_model.vibration import VibrationModel
from simulation.fault_scenarios.mechanical_faults import inject_imbalance,clear_imbalance
from simulation.fault_scenarios.vibration_detection import VibrationDetector
from simulation.fault_scenarios.current_overload import inject_overload
from simulation.fault_scenarios.current_detection import CurrentDetector
from simulation.fault_scenarios.thermal_faults import (
    inject_thermal_fault,
    clear_thermal_fault
)
from simulation.fault_scenarios.stall_faults import (
    inject_stall,
    clear_stall
)
from simulation.fault_scenarios.thermal_detection import ThermalDetector
from simulation.fault_scenarios.stall_detection import StallDetector

# Create the virtual motor
motor = DCMotor()
vibration = VibrationModel()
vibration_detector = VibrationDetector(p.TIME_STEP)
current_detector = CurrentDetector(p.TIME_STEP)
thermal_detector = ThermalDetector(p.TIME_STEP)
stall_detector = StallDetector(p.TIME_STEP)
last_printed_status = "NORMAL"
last_printed_current_status = "NORMAL"
last_print_thermal_status = "NORMAL"

# Motor protection system
motor_enabled = True
fault_latched = False
reset_requested = False
motor_ready = False
reset_denied_printed = False
RESET_REQUEST_TIME = 5.0
OVERLOAD_RESET_TIME = 12.0
start_requested = False
START_REQUEST_TIME = 6.0
REPAIR_TIME = 4.5
repair_completed = False
THERMAL_REPAIR_TIME = 40.0
THERMAL_RESET_REQUEST_TIME = 41.0
thermal_repaired = False
THERMAL_START_TIME = 110.0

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
OVERLOAD_INJECTION_TIME = 7.0
overload_injected = False
OVERLOAD_REPAIR_TIME = 11.0
overload_repaired = False
OVERLOAD_START_TIME = 13.0
THERMAL_FAULT_INJECTION_TIME = 14.0
additional_heat_power = 0.0
thermal_fault_injected = False
STALL_INJECTION_TIME = 140.0
stall_injected = False
stall_repaired = False
STALL_REPAIR_TIME = 145.0
STALL_RESET_REQUEST_TIME = 146.0
STALL_START_TIME = 148.0


for step in range(number_of_steps):

    # Inject excessive mechanical load
    if motor.time >= OVERLOAD_INJECTION_TIME and not overload_injected:
        load_torque = inject_overload()
        overload_injected = True
        print("\nCURRENT OVERLOAD INJECTED!")

    #Inject thermal fault
    if(
        motor.time >= THERMAL_FAULT_INJECTION_TIME
        and not thermal_fault_injected
    ):
        additional_heat_power = inject_thermal_fault()
        thermal_fault_injected = True

        print("\nTHERMAL FAULT INJECTED!")
        print(f"Additional heat input : {additional_heat_power} W")

    #Inject Motor Stall

    if (
        motor.time >= STALL_INJECTION_TIME
        and not stall_injected
    ):
        load_torque = inject_stall()
        stall_injected = True

        print("\nMOTOR STALL INJECTED")
        print(f"Steall load torque : {load_torque} Nm")

    if motor.time >= FAULT_INJECTION_TIME and not fault_injected:
        inject_imbalance(vibration)
        fault_injected = True
        print("MECHANICAL IMBALANCE INJECTED!")
       

    #Update motor condition
    if motor_enabled:
        motor.update(voltage, load_torque, additional_heat_power)
    else:
        motor.update(0.0, 0.0,additional_heat_power)

    #Update vibration continuosly
    acceleration = vibration.update(
        motor.angular_velocity,
        p.TIME_STEP
    )

    
    vibration_rms, vibration_status = vibration_detector.update(acceleration)

    # Monitor motor current
    current_status = current_detector.update(abs(motor.current))

    # Monitor motor temperature
    thermal_status = thermal_detector.update(motor.temperature)

    # Monitor motor stall
    stall_status = stall_detector.update(
        motor.get_rpm(),
        motor.current
    )

    # Simulate mechanical repair
    if (
        motor.time >= REPAIR_TIME
        and fault_latched
        and not repair_completed
    ):
        clear_imbalance(vibration)
        repair_completed = True
        print("\nMECHANICAL IMBALANCE REPAIRED.")

    # Simulate overload repair
    if (
        motor.time >= OVERLOAD_REPAIR_TIME
        and fault_latched
        and overload_injected
        and not overload_repaired
    ):
        load_torque = 0.0
        overload_repaired = True
        print("\nEXCESSIVE MECHANICAL LOAD REMOVED.")

    # Thermal Fault Repair

    if (
        motor.time >= THERMAL_REPAIR_TIME
        and fault_latched
        and thermal_fault_injected
        and not thermal_repaired
    ):
        additional_heat_power = clear_thermal_fault()
        thermal_repaired = True

        print("\nTHERMAL FAULT REPAIRED.")
        print("Additional heat source removed.")

    if(
        motor.time >= STALL_REPAIR_TIME
        and fault_latched
        and stall_injected
        and not stall_repaired
    ):
        load_torque = clear_stall()
        stall_repaired = True

        print("\nMOTOR STALL REPAIRED.")
        print("Mechanical obstruction removed.")

    # Operation Reset

    if (
        (
            motor.time >= RESET_REQUEST_TIME
            and not overload_injected
        )
        or (
            motor.time >= OVERLOAD_RESET_TIME
            and overload_injected
            and overload_repaired
        )
        or (
            motor.time >= THERMAL_RESET_REQUEST_TIME
            and thermal_fault_injected
            and thermal_repaired
        )
        or (
            motor.time >= STALL_RESET_REQUEST_TIME
            and stall_injected
            and stall_repaired
        )
    ) and fault_latched and not reset_requested:
        
        reset_requested = True
        print("\nOPERATOR REQUESTED FAULT RESET")

    # Manual Fault Reset

    if fault_latched and reset_requested:

        if (
            abs(motor.get_rpm()) < 1.0
            and abs(motor.current) < 0.1
            and vibration_rms < 1.5
            and (not overload_injected or overload_repaired)
            and (not stall_injected or stall_repaired)
            and motor.temperature < 70.0
        ):
            fault_latched = False
            motor_ready = True
            reset_requested = False
            reset_denied_printed = False

            print("\nFAULT RESET SUCCESSFUL.")
            print("Motor is READY. Awaiting START command.")

        elif not reset_denied_printed:
            print("RESET PENDING: Motor conditions are not safe yet.")
            reset_denied_printed = True

    # FAULT STATUS DISPLAY

    if not fault_latched and vibration_status != last_printed_status:
        print(
            f"Time : {motor.time :.2f}s |"
            f"Vibration RMS: {vibration_rms:.3f} m/s² | "
            f"Status: {vibration_status}"
        )
        last_printed_status = vibration_status

    # Display current overload status only when it changes
    if current_status != last_printed_current_status:
        print(
            f"Time: {motor.time:.2f}s | "
            f"Current: {abs(motor.current):.3f} A | "
            f"Status: {current_status}"
        )

        last_printed_current_status = current_status

    #Display thermal status only when it changes

    if thermal_status != last_print_thermal_status:
        print(
            f"Time : {motor.time :.2f}s |"
            f"Temperature : {motor.temperature : .2f} °C |"
            f"Status : {thermal_status}"
        )

        last_print_thermal_status = thermal_status

    # CRITICAL FAULT PROTECTION

    if vibration_status == "CRITICAL" and not fault_latched:
        motor_enabled = False
        fault_latched = True

    # Motor Stall protection

    if stall_status == "STALL" and not fault_latched:
        motor_enabled = False
        fault_latched = True

        print("\nMOTOR STALL DETECTED !")
        print("CRITICAL : Motor shutdown initiated.")

    # Current overload protection
    if current_status == "CRITICAL" and not fault_latched:
        motor_enabled = False
        fault_latched = True
        print("\nCRITICAL CURRENT OVERLOAD! MOTOR SHUTDOWN INITIATED.")

    # Thermal Overload protection

    if thermal_status == "CRITICAL" and not fault_latched:
        motor_enabled = False
        fault_latched = True

        print("\nCRITICAL TEMPERATURE ! MOTOR SHUTDOWN INTIATED")

    # Operator start requests

    if (
        motor_ready
        and not motor_enabled
        and not fault_latched
        and (
            (motor.time >= START_REQUEST_TIME and not start_requested)
            or
            (motor.time >= OVERLOAD_START_TIME and start_requested)
            or
            (motor.time >= THERMAL_START_TIME and not start_requested)
        )
    ):
        if not start_requested:
            start_requested = True
        else:
            start_requested = False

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
    if FAULT_INJECTION_TIME + 0.1 <= t < FAULT_INJECTION_TIME + 0.6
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
