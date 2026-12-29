# Motor Stall Detection

STALL_RPM_THRESHOLD = 50.0
STALL_CURRENT_THRESHOLD = 1.0

STALL_PERSISTENCE = 0.5

class StallDetector:

    def __init__(self,time_step):
        self.time_step = time_step
        self.stall_timer = 0.0
        self.status = "NORMAL"

    def update(self,rpm,current):
        if(
            abs(rpm) < STALL_RPM_THRESHOLD
            and abs(current) > STALL_CURRENT_THRESHOLD
        ):
            self.stall_timer += self.time_step
        else :
            self.stall_timer = 0.0

        if self.stall_timer >= STALL_PERSISTENCE:
            self.status = "STALL"
        else : 
            self.status = "NORMAL"

        return self.status

    def reset(self):
        self.stall_timer = 0.0
        self.status = "NORMAL"