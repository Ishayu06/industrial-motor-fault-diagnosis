# ==========================================
# CURRENT OVERLOAD FAULT SCENARIO
# ==========================================

# Mechanical load conditions
NORMAL_LOAD_TORQUE = 0.0       # Nm
OVERLOAD_TORQUE = 0.03         # Nm

def inject_overload():
    return OVERLOAD_TORQUE