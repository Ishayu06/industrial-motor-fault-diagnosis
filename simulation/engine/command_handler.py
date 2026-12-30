class CommandHandler:

    def __init__(self, engine):
        self.engine = engine

    def execute(self, command, params=None):

        if params is None:
            params = {}

        controller = self.engine.controller

        if command == "START_MOTOR":
            return controller.start_motor()

        elif command == "STOP_MOTOR":
            return controller.stop_motor()

        elif command == "GET_STATUS":
            return self.engine.get_telemetry()

        elif command == "INJECT_FAULT":
            fault_name = params.get("fault_name")

            if not fault_name:
                return{"success" : False, "message" : "Fault name required"}

            success = controller.inject_fault(fault_name)
            return{"success" : success}

        elif command == "REPAIR_FAULT":
            fault_name = params.get("fault_name")

            if not fault_name : 
                return{"success" : False, "message" : "Fault name required"}

            success = controller.repair_fault(fault_name)
            return{"success" : success}

        
        elif command == "RESET_FAULT":
            success = controller.request_reset()
            return {"success": success}

        elif command == "SET_LOAD":
            load = params.get("load_torque")

            if load is None:
                return {"success": False, "message": "Load value required."}

            try:
                load = float(load)
            except (TypeError, ValueError):
                return {"success": False, "message": "Load must be numeric."}

            if load < 0:
                return {"success": False, "message": "Load cannot be negative."}

            success = controller.set_load(load)
            return {"success": success}
        
                       

        else:
            return {
                "success": False,
                "message": "Unknown command."
            }