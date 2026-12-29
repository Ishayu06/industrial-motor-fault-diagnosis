from simulation.engine.simulation_engine import SimulationEngine

engine = SimulationEngine()
controller = engine.controller

controller.start_motor()

for _ in range(10000):
    engine.step()

print("\nMOTOR STATUS : ",controller.get_status())
print("RPM : ", round(engine.rpm,2))
print("CURRENT : ", round(engine.current,3))
print("TEMPERATURE : ", round(engine.temperature,2))

print("\n========== MECHANICAL FAULT TEST ==========")

controller.inject_fault("MECHANICAL")

for _ in range(10000):
    engine.step()

print("\nMOTOR STATUS : ", controller.get_status())
print("TRIP CAUSE : ", controller.trip_cause)
print("RPM :", round(engine.rpm,2))
print("VIBRATION RMS : ", round(engine.vibration_rms,3))

print("\nWAITING FOR MOTOR TO STOP...")

for _ in range(30000):
    engine.step()

print("\nPOST-SHUTDOWN READINGS")
print("MOTOR STATUS:", controller.get_status())
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))
print("VIBRATION RMS:", round(engine.vibration_rms, 3))

controller.repair_fault("MECHANICAL")

controller.request_reset()

for _ in range(100):
    engine.step()

print("\nAFTER RESET")
print("MOTOR STATUS : ",controller.get_status())
print("FAULT LATCHED : ",controller.fault_latched)

print("\n========== RESTART TEST ==========")

controller.start_motor()

for _ in range(10000):
    engine.step()

print("MOTOR STATUS:", controller.get_status())
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))
print("VIBRATION RMS:", round(engine.vibration_rms, 3))
print("TRIP CAUSE:", controller.trip_cause)

print("\n========== CURRENT OVERLOAD TEST ==========")

controller.inject_fault("OVERLOAD")

for _ in range(30000):
    engine.step()

print("\nOVERLOAD TEST RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("TRIP CAUSE:", controller.trip_cause)
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))
print("TEMPERATURE:", round(engine.temperature, 2))

print("\n========== OVERLOAD RECOVERY TEST ==========")

controller.repair_fault("OVERLOAD")

controller.request_reset()

for _ in range(100):
    engine.step()

print("\nAFTER RESET")
print("MOTOR STATUS:", controller.get_status())
print("FAULT LATCHED:", controller.fault_latched)

controller.start_motor()

for _ in range(10000):
    engine.step()

print("\nAFTER RESTART")
print("MOTOR STATUS:", controller.get_status())
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))
print("TRIP CAUSE:", controller.trip_cause)

print("\n========== THERMAL FAULT TEST ==========")

controller.inject_fault("THERMAL")

for _ in range(500000):
    engine.step()

    if controller.fault_latched:
        break

print("\nTHERMAL TEST RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("TRIP CAUSE:", controller.trip_cause)
print("TEMPERATURE:", round(engine.temperature, 2))
print("CURRENT:", round(engine.current, 3))
print("RPM:", round(engine.rpm, 2))

print("\n========== THERMAL RECOVERY TEST ==========")

# Allow the motor to stop
for _ in range(30000): 
    engine.step()

# Repair the thermal fault
controller.repair_fault("THERMAL")

# Request reset while the motor is still hot
controller.request_reset()

print("\nCOOLING MOTOR...")

for _ in range(2000000):
    engine.step()

    if not controller.fault_latched:
        break

print("\nTHERMAL RECOVERY RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("FAULT LATCHED:", controller.fault_latched)
print("TEMPERATURE:", round(engine.temperature, 2))
print("RPM:", round(engine.rpm, 2))

print("\n========== STALL FAULT TEST ==========")

# Restart motor after thermal recovery
controller.start_motor()

for _ in range(10000):
    engine.step()

#Inject Stall Fault
controller.inject_fault("STALL")

for _ in range(100000):
    engine.step()

    if controller.fault_latched:
        break

print("\nSTALL TEST RESULTS")
print("MOTOR STATUS : ",controller.get_status())
print("TRIP CAUSE : ",controller.trip_cause)
print("RPM : ",round(engine.rpm,2))
print("CURRENT : ",round(engine.current,3))
print("TEMPERATURE : ",round(engine.temperature,2))

print("\n========== STALL RECOVERY TEST ==========")

# Allow motor to stop completely
for _ in range(30000):
    engine.step()

# Repair stall condition
controller.repair_fault("STALL")

# Request reset
controller.request_reset()

# Allow reset to complete
for _ in range(1000):
    engine.step()

print("\nSTALL RECOVERY RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("FAULT LATCHED:", controller.fault_latched)
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))

print("\n========== COMBINED FAULT TEST ==========")

# Start motor
controller.start_motor()

for _ in range(10000):
    engine.step()

# Inject two faults
controller.inject_fault("MECHANICAL")
controller.inject_fault("OVERLOAD")

print("\nACTIVE FAULTS:", controller.active_faults)
print("TOTAL FAULT LOAD:", controller.fault_load_torque)

print("\n========== COMBINED FAULT DETECTION ==========")

for _ in range(100000):
    engine.step()

    if controller.fault_latched:
        break

print("\nCOMBINED FAULT RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("TRIP CAUSE:", controller.trip_cause)
print("ACTIVE FAULTS:", controller.active_faults)
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))
print("VIBRATION RMS:", round(engine.vibration_rms, 3))

print("\n========== COMBINED FAULT RECOVERY ==========")

# Allow motor to stop
for _ in range(30000):
    engine.step()

# Repair only mechanical fault
controller.repair_fault("MECHANICAL")

# Request reset with overload still active
controller.request_reset()

for _ in range(1000):
    engine.step()

print("\nAFTER PARTIAL REPAIR")
print("MOTOR STATUS:", controller.get_status())
print("FAULT LATCHED:", controller.fault_latched)
print("ACTIVE FAULTS:", controller.active_faults)

print("\n========== COMPLETE COMBINED RECOVERY ==========")

# Repair remaining fault
controller.repair_fault("OVERLOAD")

# Reset request is already pending, so don't request it again
for _ in range(1000):
    engine.step()

print("\nFINAL RECOVERY RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("FAULT LATCHED:", controller.fault_latched)
print("ACTIVE FAULTS:", controller.active_faults)
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))

print("\n========== DYNAMIC LOAD TEST ==========")

# Start motor

controller.start_motor()

for _ in range(10000):
    engine.step()

# Record baseline

print("\nBASELINE")
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))

# Increase mechanical load

controller.set_load(0.01)

for _ in range(10000):
    engine.step()

print("\nAFTER SECOND LOAD INCREASE")
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))

# Increase load further
controller.set_load(0.03)

for _ in range(10000):
    engine.step()

print("\nAFTER SECOND LOAD INCREASE")
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))

print("\n========== SUSTAINED LOAD TEST ==========")

for _ in range(30000):
    engine.step()

    if controller.fault_latched:
        break

print("\nSUSTAINED LOAD RESULTS")
print("MOTOR STATUS:", controller.get_status())
print("TRIP CAUSE:", controller.trip_cause)
print("RPM:", round(engine.rpm, 2))
print("CURRENT:", round(engine.current, 3))