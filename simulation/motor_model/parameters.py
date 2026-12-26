
# ==========================================
# VIRTUAL DC MOTOR - SIMULATION PARAMETERS
# ==========================================

# Electrical parameters
SUPPLY_VOLTAGE = 12.0       # Volts
ARMATURE_RESISTANCE = 2.0   # Ohms
ARMATURE_INDUCTANCE = 0.005 # Henry

# Motor constants
TORQUE_CONSTANT = 0.05      # Nm/A
BACK_EMF_CONSTANT = 0.05    # V/(rad/s)

# Mechanical parameters
ROTOR_INERTIA = 0.0001      # kg.m^2
FRICTION_COEFFICIENT = 0.0001  # Nm/(rad/s)

# Thermal parameters
AMBIENT_TEMPERATURE = 25.0  # Celsius
THERMAL_RESISTANCE = 2.0    # Celsius/Watt
THERMAL_CAPACITANCE = 100.0 # Joules/Celsius

# Simulation parameters
TIME_STEP = 0.0001           # Seconds
SIMULATION_DURATION = 150.0  # Seconds
