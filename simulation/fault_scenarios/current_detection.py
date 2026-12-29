# ==========================================
# CURRENT OVERLOAD DETECTION
# ==========================================

# Current detection thresholds
WARNING_CURRENT = 0.75       # Amperes
CRITICAL_CURRENT = 0.90      # Amperes

# Persistence parameters
WARNING_PERSISTENCE = 1.0    # Seconds
CRITICAL_PERSISTENCE = 2.0  # Seconds

class CurrentDetector:

    def __init__(self, time_step):
        self.time_step = time_step

        # Persistence timers
        self.warning_timer = 0.0
        self.critical_timer = 0.0

        # Detection status
        self.status = "NORMAL"

    def update(self, current):

        # Check critical overload
        if current >= CRITICAL_CURRENT:
            self.critical_timer += self.time_step
        else:
            self.critical_timer = 0.0

        # Check warning overload
        if current >= WARNING_CURRENT:
            self.warning_timer += self.time_step
        else:
            self.warning_timer = 0.0

        # Determine status
        if self.critical_timer >= CRITICAL_PERSISTENCE:
            self.status = "CRITICAL"

        elif self.warning_timer >= WARNING_PERSISTENCE:
            self.status = "WARNING"

        else:
            self.status = "NORMAL"

        return self.status

    def reset(self):
        self.warning_timer = 0.0
        self.critical_timer = 0.0
        self.status = "NORMAL"