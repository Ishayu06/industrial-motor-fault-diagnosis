# Physical equations of a dc motor 

from . import parameters as p   

# 1. Electrical model 

def electrical_derivative(voltage, current, angular_velocity):
    rate_of_current_change =  (
        voltage - 
        current*p.ARMATURE_RESISTANCE -
        p.BACK_EMF_CONSTANT*angular_velocity
    )/p.ARMATURE_INDUCTANCE

    return rate_of_current_change

# 2. Mechanical Model 

def mechanical_derivative(current, angular_velocity, load_torque):
    net_torque = (
        p.TORQUE_CONSTANT*current -
        p.FRICTION_COEFFICIENT*angular_velocity - 
        load_torque
    )

    angular_accelaration = net_torque/p.ROTOR_INERTIA

    return angular_accelaration

# 3. Thermal Model 

def thermal_derivative(current, temperature, additional_heat_power = 0.0):
    heat_generated = (
        (current**2) * p.ARMATURE_RESISTANCE 
    )

    heat_generated += additional_heat_power 

    COOLING_MULTIPLIER = 5.0
    heat_dissipated = (
        COOLING_MULTIPLIER* (temperature - p.AMBIENT_TEMPERATURE)/p.THERMAL_RESISTANCE
    )

    temperature_rate = (heat_generated - heat_dissipated)/p.THERMAL_CAPACITANCE

    return temperature_rate

    


