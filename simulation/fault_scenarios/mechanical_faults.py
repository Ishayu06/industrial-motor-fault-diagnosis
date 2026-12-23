# Mechanical Fault Scenarios

# Healthy motor eccentric mass
HEALTHY_ECCENTRIC_MASS = 0.001 #KG
#Faulty motor eccentric mass
FAULTY_ECCENTRIC_MASS = 0.005 #KG

def inject_imbalance(vibration_model):
    vibration_model.eccentric_mass = FAULTY_ECCENTRIC_MASS
def clear_imbalance(vibration_model):
    vibration_model.eccentric_mass = HEALTHY_ECCENTRIC_MASS