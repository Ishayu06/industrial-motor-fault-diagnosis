from simulation.engine.simulation_engine import SimulationEngine
from simulation.engine.command_handler import CommandHandler

engine = SimulationEngine()
handler = CommandHandler(engine)

# 1. Initial status
print("\n===== INITIAL STATUS =====")
print(handler.execute("GET_STATUS"))

# 2. Start motor
print("\n===== START MOTOR =====")
print(handler.execute("START_MOTOR"))

# 3. Adjust load
print("\n===== SET LOAD =====")
print(handler.execute("SET_LOAD", {"load_torque": 0.010}))

# 4. Inject overload
print("\n===== INJECT OVERLOAD =====")
print(handler.execute("INJECT_FAULT", {"fault_name": "OVERLOAD"}))

# 5. Check telemetry
print("\n===== FAULT STATUS =====")
print(handler.execute("GET_STATUS"))

# 6. Repair overload
print("\n===== REPAIR OVERLOAD =====")
print(handler.execute("REPAIR_FAULT", {"fault_name": "OVERLOAD"}))

# 7. Stop motor
print("\n===== STOP MOTOR =====")
print(handler.execute("STOP_MOTOR"))

# 8. Invalid command
print("\n===== INVALID COMMAND =====")
print(handler.execute("FLY_MOTOR"))