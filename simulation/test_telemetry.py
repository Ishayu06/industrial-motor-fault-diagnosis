from simulation.engine.simulation_engine import SimulationEngine

engine = SimulationEngine()

# Initial motor telemetry
print("\n========== INITIAL TELEMETRY ==========")
print(engine.get_telemetry())

# Start motor
engine.controller.start_motor()

# Advance simulation
for _ in range(10000):
    engine.step()

# Running motor telemetry
print("\n========== RUNNING TELEMETRY ==========")
print(engine.get_telemetry())

# Inject mechanical overload through excessive load
engine.controller.set_load(122.2)

for _ in range(10000):
    engine.step()

print("\n========== FAULT TELEMETRY ==========")
print(engine.get_telemetry())