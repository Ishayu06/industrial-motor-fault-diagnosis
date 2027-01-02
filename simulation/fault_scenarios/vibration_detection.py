# ==========================================
# VIBRATION FAULT DETECTION
# ==========================================

import numpy as np

# Detection thresholds
WARNING_THRESHOLD = 1.5       # m/s^2
CRITICAL_THRESHOLD = 3.0      # m/s^2

# Timing parameters
RMS_WINDOW = 0.2               # seconds
WARNING_PERSISTENCE = 0.5      # seconds
CRITICAL_PERSISTENCE = 8     # seconds

class VibrationDetector:

    def __init__(self, time_step):
        self.time_step = time_step

        # Rolling RMS buffer
        self.window_size = int(RMS_WINDOW / time_step)
        self.acceleration_buffer = []

        # Persistence timers    
        self.warning_timer = 0.0
        self.critical_timer = 0.0

        # Fault status
        self.status = "NORMAL"

    
    def update(self, acceleration):

        # Add latest acceleration reading
        self.acceleration_buffer.append(acceleration)

        # Maintain rolling RMS window
        if len(self.acceleration_buffer) > self.window_size:
            self.acceleration_buffer.pop(0)

        # Calculate RMS
        rms = np.sqrt(np.mean(np.square(self.acceleration_buffer)))

        # Critical detection
        if rms >= CRITICAL_THRESHOLD:
            self.critical_timer += self.time_step
        else:
            self.critical_timer = 0.0

        # Warning detection
        if rms >= WARNING_THRESHOLD:
            self.warning_timer += self.time_step
        else:
            self.warning_timer = 0.0

        # Determine detector state
        if self.critical_timer >= CRITICAL_PERSISTENCE:
            self.status = "CRITICAL"

        elif (
            self.warning_timer >= WARNING_PERSISTENCE
            and self.status != "CRITICAL"
        ):
            self.status = "WARNING"

        elif rms < WARNING_THRESHOLD:
            self.status = "NORMAL"

        return rms, self.status

    def reset(self):
        self.acceleration_buffer.clear()

        self.warning_timer = 0.0
        self.critical_timer = 0.0

        self.status = "NORMAL"