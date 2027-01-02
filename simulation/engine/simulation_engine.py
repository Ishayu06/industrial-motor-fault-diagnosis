from simulation.motor_model.motor import DCMotor
from simulation.motor_model.vibration import VibrationModel
from simulation.controller.motor_controller import MotorController
from simulation.fault_scenarios.vibration_detection import VibrationDetector
from simulation.motor_model import parameters as p
from simulation.fault_scenarios.thermal_detection import ThermalDetector
from simulation.fault_scenarios.stall_detection import StallDetector
from simulation.fault_scenarios.current_detection import CurrentDetector

class SimulationEngine :

    def __init__(self):
        self.motor = DCMotor()
        self.vibration = VibrationModel()
        self.vibration_detector = VibrationDetector(p.TIME_STEP)
        self.thermal_detector = ThermalDetector(p.TIME_STEP)
        self.stall_detector = StallDetector(p.TIME_STEP)
        self.current_detector = CurrentDetector(p.TIME_STEP)
        self.temperature = p.AMBIENT_TEMPERATURE

        self.controller = MotorController(
            self.motor,
            self.vibration
        )

        self.motor_run_time = 0.0
        self.time = 0.0
        self.rpm = 0.0
        self.current = 0.0
        self.vibration_rms = 0.0
        self.vibration_status = "NORMAL"
        self.thermal_status = "NORMAL"
        self.current_status = "NORMAL"
        self.stall_status = "NORMAL"
        self.voltage = 12.0
        self.running = False

        #Detector Event history

        self.event_history = []
        self.event_counter = 0

        self.previous_detector_states = {
            "vibration" : "NORMAL",
            "thermal" : "NORMAL",
            "current" : "NORMAL",
            "stall" : "NORMAL"
        }


    def record_detector_events(self):

        detector_states = {
            "vibration": self.vibration_status,
            "thermal": self.thermal_status,
            "current": self.current_status,
            "stall": self.stall_status
        }

        for detector, current_state in detector_states.items():

            previous_state = self.previous_detector_states[detector]

            # Record only WARNING and CRITICAL transitions
            if current_state != previous_state:

                severity = current_state

                if current_state == "STALL":
                    severity = "CRITICAL"

                if severity in ("WARNING", "CRITICAL"):

                    self.event_counter += 1

                    event = {
                        "id": self.event_counter,
                        "time_s": round(self.time, 2),
                        "detector": detector,
                        "severity": severity,
                        "message": (
                            f"{detector.upper()} {severity} detected."
                        ),
                        "acknowledged": False
                    }

                    self.event_history.append(event)

                    # Keep the latest 100 events
                    if len(self.event_history) > 100:
                        self.event_history.pop(0)

            self.previous_detector_states[detector] = current_state


    def step(self):
        dt = p.TIME_STEP

        if self.controller.motor_enabled:
            self.motor_run_time += dt

        else:
            self.motor_run_time = 0.0

        voltage = (
            self.voltage
            if self.controller.motor_enabled
            else 0.0           
        )

        total_load = (
            self.controller.load_torque + self.controller.fault_load_torque
        )

        self.motor.update(
            voltage,
            total_load,
            self.controller.additional_heat_power
        )

        acceleration = self.vibration.update(
            self.motor.angular_velocity,
            dt
        )

        self.vibration_rms, self.vibration_status = (
            self.vibration_detector.update(acceleration)
        )

        

        if self.vibration_status != getattr(self, "_previous_vibration_status", None):
            print(
                f"[VIBRATION] RMS: {self.vibration_rms:.3f} | "
                f"Status: {self.vibration_status} | "
                f"Time: {self.time:.2f}s"
            )
            self._previous_vibration_status = self.vibration_status

        self.time = self.motor.time
        self.current = self.motor.current
        self.rpm = self.motor.get_rpm()
        self.temperature = self.motor.temperature
        self.thermal_status = self.thermal_detector.update(self.temperature)

        self.current_status = self.current_detector.update(self.current)

        self.stall_status = "NORMAL"

        if self.motor_run_time >= 1.0:
            self.stall_status = self.stall_detector.update(
                self.rpm,
                self.current
            )

        self.record_detector_events()

        # Apply Fault Priority

        if not self.controller.fault_latched:
            if self.vibration_status == "CRITICAL":
                self.controller.trigger_fault("MECHANICAL IMBALANCE")

            elif self.stall_status == "STALL":
                self.controller.trigger_fault("STALL")

            elif self.current_status == "CRITICAL":
                self.controller.trigger_fault("OVERLOAD")

            elif self.thermal_status == "CRITICAL":
                self.controller.trigger_fault("THERMAL")

        
        # Safe Stopping Block

        if (
            not self.controller.motor_enabled
            and not self.controller.fault_latched
            and not self.controller.motor_ready
            and abs(self.rpm) < 1.0
            and abs(self.current) < 0.1
        ) : 
            self.controller.motor_ready = True
            self.controller.emit_event(
                "MOTOR HAS SAFELY STOPPED. STATUS : READY."
            )

        # Pending reset evaluation

        if self.controller.reset_requested:
            reset_successfull = self.controller.complete_reset(
                self.rpm,
                self.current,
                self.vibration_rms,
                self.temperature,
                not self.controller.active_faults
            )

            if reset_successfull:
                self.reset_detectors()

    def reset_detectors(self):

        self.vibration_detector.reset()
        self.thermal_detector.reset()
        self.current_detector.reset()
        self.stall_detector.reset()

        self.vibration_rms = 0.0
        self.vibration_status = "NORMAL"

        self.controller.emit_event("ALL DETECTORS RESET SUCCESFULLY.")

    def get_telemetry(self):

        return{
            "source" : "VIRTUAL",
            "simulation_time_s" : round(self.time,2),

            "motor" : {
                "status" : self.controller.get_status(),
                "rpm" : round(self.rpm,2),
                "current_a" : round(self.current,3),
                "temperature_c" : round(self.temperature,2),
                "vibration_rms" : round(float(self.vibration_rms),3),
                "load_torque_nm" : round(self.controller.load_torque,3)
            },

            "protection"  :{
                "fault_latched":self.controller.fault_latched,
                "trip_cause" : self.controller.trip_cause
            },

            "detectors" : {
                "vibration" : self.vibration_status,
                "thermal" : self.thermal_status,
                "current" : self.current_status,
                "stall" : (
                    "CRITICAL"
                    if self.stall_status == "STALL"
                    else self.stall_status
                )
            },

            "faults" : {
                "injected" : sorted(self.controller.active_faults),
                "latched" : self.controller.trip_cause
            },

            "events" : self.event_history[-20:]
        }
