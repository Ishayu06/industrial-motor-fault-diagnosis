from simulation.fault_scenarios.mechanical_faults import (
    inject_imbalance,
    clear_imbalance
)
from simulation.fault_scenarios.current_overload import inject_overload
from simulation.fault_scenarios.thermal_faults import (
    inject_thermal_fault,
    clear_thermal_fault
)
from simulation.fault_scenarios.stall_faults import (
    inject_stall
)


class MotorController : 
    def __init__(self, motor, vibration):
        self.motor = motor
        self.vibration = vibration

        self.event_queue = None
        self.motor_enabled = False
        self.motor_ready = True
        self.fault_latched = False
        self.reset_requested = False
        self.load_torque = 0.0
        self.trip_cause = None
        self.trip_load_torque = 0.0
        self.trip_condition_corrected = False

        self.active_faults = set()
        self.fault_load_torque = 0.0
        self.additional_heat_power = 0.0

        self.fault_loads = {}

    def emit_event(self, messsage):
        if self.event_queue is not None:
            self.event_queue.put(messsage)
        else:
            print(messsage)


    def start_motor(self):
        if self.fault_latched:
            print("\nSTART DENIED : A fault is currently latched.")
            return False

        if not self.motor_ready:
            print("\n START DENIED : Motor is not READY.")
            return False

        if self.motor_enabled:
            print("Motor is already running.")
            return False

        self.motor_enabled = True
        self.motor_ready = False

        print("MOTOR STARTED SUCCESFULLY!")
        return True

    def stop_motor(self):

        if not self.motor_enabled:
            print("Motor is already stopped.")
            return False
        self.motor_enabled = False
        self.motor_ready = False

        print("MOTOR STOPPED SUCCESFULLY.")
        print("Waiting for motor to reach a safe stopped condition.")
        return True 

   
    def trigger_fault(self, fault_name):

        if self.fault_latched:
            print("A fault is already latched.")
            return False

        self.motor_enabled = False
        self.motor_ready = False
        self.fault_latched = True
        self.reset_requested = False
        self.trip_cause = fault_name
        self.trip_load_torque = self.load_torque
        self.trip_condition_corrected = False

        self.emit_event(f"CRITICAL FAULT DETECTED : {fault_name}")
        self.emit_event("PROTECTIVE MOTOR SHUTDOWN INITIATED.")

        return True 

    def request_reset(self):

        if not self.fault_latched:
            print("RESET DENIED: No fault is currently latched.")
            return False

        if self.reset_requested:
            print("A reset request is already pending.")
            return False

        self.reset_requested = True

        print("\nOPERATOR REQUESTED FAULT RESET.")
        print("Checking motor safety conditions...")

        return True

    def complete_reset(
            self,
            rpm,
            current,
            vibration_rms,
            temperature,
            faults_cleared
    ) :
        if not self.fault_latched or not self.reset_requested:
            return False

        safe_conditions = (
            abs(rpm) < 1.0
            and abs(current) < 0.1
            and vibration_rms < 1.5
            and temperature < 70.0
            and faults_cleared
        )

        if not safe_conditions:
            return False

        self.fault_latched = False
        self.reset_requested = False
        self.trip_cause = None
        self.trip_load_torque = 0.0
        self.trip_condition_corrected = False
        self.motor_enabled = False
        self.motor_ready = True

        self.emit_event("\nFAULT RESET SUCCESSFUL.")
        self.emit_event("Motor is Ready. Awaiting START command.")

        return True

    def set_load(self,load_torque):
        if load_torque < 0:
            print("INVALID LOAD : Torque cannot be negative.")
            return False
        self.load_torque = load_torque
        if (
            self.fault_latched
            and self.trip_cause in ("OVERLOAD","STALL")
            and load_torque < self.trip_load_torque
        ):
            self.trip_condition_corrected = True
        print(f"Mechanical load set to {load_torque:.3f} Nm")

        return True

    def inject_fault(self, fault_name):

        fault_name = fault_name.upper()

        if not self.motor_enabled or self.fault_latched:
            print("FAULT INJECTION DENIED : Motor is not running.")
            return False

        if fault_name in self.active_faults:
            print(f"{fault_name} is already active.")
            return False

        if fault_name == "MECHANICAL":
            inject_imbalance(self.vibration)

        elif fault_name == "OVERLOAD":
            self.fault_loads[fault_name] = inject_overload()

        elif fault_name == "THERMAL":
            self.additional_heat_power += inject_thermal_fault()

        elif fault_name == "STALL":
            self.fault_loads[fault_name] = inject_stall()

        else:
            print("INVALID FAULT SELECTION.")
            return False

        self.active_faults.add(fault_name)

        self.fault_load_torque = sum(self.fault_loads.values())

        print(f"\n{fault_name} FAULT INJECTED.")

        return True

    def repair_fault(self, fault_name):

        fault_name = fault_name.upper()

        if fault_name not in self.active_faults:

        # Handle warning stage overload/stall after load reduction

            if(
                not self.fault_latched
                and fault_name in ("OVERLOAD","STALL")
                and self.load_torque <= 0.001
            ):
                print(f"\nWARNING CONDITION CORRECTED : {fault_name}")
                return True

        # Handle automatically detected overload
            if (
                fault_name == self.trip_cause
                and self.fault_latched
                and fault_name in ("OVERLOAD","STALL")
            ):          
                if not self.trip_condition_corrected:
                    print(f"{fault_name} REPAIR DENIED: Reduce the mechanical load first.")
                    return False

                self.trip_condition_corrected = False
                print(f"\nDETECTED {fault_name} CONDITION CORRECTED.")
                print("You may now request a motor fault reset.")
                return True

            print(f"{fault_name} is not currently active")
            return False

        if fault_name == "MECHANICAL":
            clear_imbalance(self.vibration)

        elif fault_name == "OVERLOAD":
            self.fault_loads.pop(fault_name, None)

        elif fault_name == "THERMAL" :
            self.additional_heat_power = clear_thermal_fault()

        elif fault_name == "STALL":
            self.fault_loads.pop(fault_name,None)

        self.active_faults.remove(fault_name)
        self.fault_load_torque = sum(self.fault_loads.values())
        print(f"\n{fault_name} FAULT REPAIRED.")
        return True

    def get_status(self):
        if self.fault_latched:
            return "FAULT"
        if self.motor_enabled:
            return "RUNNING"
        if self.motor_ready:
            return "READY"
        return "STOPPING"
        