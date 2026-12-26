# Motor Stall Fault Scenarios

# Mechanical load sufficient to stall the sustained motor
STALL_LOAD_TORQUE = 0.5 #Nm

def inject_stall():
    return STALL_LOAD_TORQUE

def clear_stall():
    return 0.0
