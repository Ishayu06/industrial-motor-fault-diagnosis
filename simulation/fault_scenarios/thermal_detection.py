# Thermal Fault Detection

WARNING_TEMPERATURE = 70.0
CRITICAL_TEMPERATURE = 85.0

WARNING_PERSISTENCE = 1.0
CRITICAL_PERSISTENCE = 1.0

class ThermalDetector :

    def __init__(self,time_step):
        self.time_step = time_step

        self.warning_timer = 0.0
        self.critical_timer = 0.0

        self.status = "NORMAL"

    def update(self,temperature):
        if temperature >= CRITICAL_TEMPERATURE : 
            self.critical_timer += self.time_step
        else:
            self.critical_timer = 0.0

        if temperature >= WARNING_TEMPERATURE : 
            self.warning_timer += self.time_step
        else:
            self.warning_timer = 0.0

        if self.critical_timer >= CRITICAL_PERSISTENCE : 
            self.status = "CRITICAL"
        elif self.warning_timer >= WARNING_PERSISTENCE:
            self.status = "WARNING"
        else : 
            self.status = "NORMAL"

        return self.status
    
    def reset(self):
        self.warning_timer = 0.0
        self.critical_timer = 0.0
        self.status = "NORMAL"