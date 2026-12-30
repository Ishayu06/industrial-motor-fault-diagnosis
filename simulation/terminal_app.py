import threading
import time
import queue

from prompt_toolkit import PromptSession
from simulation.engine.simulation_engine import SimulationEngine
from prompt_toolkit.patch_stdout import patch_stdout

def display_menu(engine):
    print("\n==============MOTOR CONTROL MENU================")
    print(f"Motor Status : {engine.controller.get_status()}")
    print("------------------------------------------------")
    print("1. Start Motor")
    print("2. Stop Motor")
    print("3. Inject Fault")
    print("4. Repair Fault")
    print("5. Reset Fault")
    print("6. Adjust Mechanical Load")
    print("7. View Motor Status")
    print("8. Exit")
    print("-----------------------------------------------")

def run_simulation(engine, stop_event,engine_lock):

    while not stop_event.is_set():

        for _ in range(100):
            if stop_event.is_set():
                break
            with engine_lock:
                engine.step()
            
        time.sleep(0.01)

def display_status(engine,engine_lock):

    with engine_lock:
        print("\n========== MOTOR STATUS ==========")

        print(f"Motor Status : {engine.controller.get_status()}")
        print(f"RPM : {engine.rpm : .2f}")
        print(f"Current : {engine.current : .3f}A")
        print(f"Temperature : {engine.temperature : .2f}°C")
        print(f"Vibration : {engine.vibration_rms : .3f} m/s^2")

        print(f"Active Faults : {engine.controller.active_faults}")
        print("==================================")

def inject_fault_menu(engine,engine_lock,event_queue,session):

    print("\n========== INJECT FAULT ==========")
    print("1. Mechanical Imbalance")
    print("2. Current Overload")
    print("3. Thermal Fault")
    print("4. Motor Stall")
    print("5. Back")

    choice = session.prompt("\nSelect fault : ")
    

    fault_map = {
        "1" : "MECHANICAL",
        "2" : "OVERLOAD",
        "3" : "THERMAL",
        "4" : "STALL"
    }

    if choice in fault_map:
        with engine_lock:
            engine.controller.inject_fault(fault_map[choice])

    elif choice == "5":
        return

    else:
        print("Invalid Selection")

def repair_fault_menu(engine,engine_lock,event_queue,session):

    print("\n========== REPAIR FAULT ==========")
    print("1. Mechanical Imbalance")
    print("2. Current Overload")
    print("3. Thermal Fault")
    print("4. Motor Stall")
    print("5. Back")

    choice = session.prompt("\nSelect fault to repair : ")
    

    fault_map = {
        "1" : "MECHANICAL",
        "2" : "OVERLOAD",
        "3" : "THERMAL",
        "4" : "STALL"
    }

    if choice in fault_map:
        with engine_lock:
            engine.controller.repair_fault(fault_map[choice])

    elif choice == "5":
        return
    else : 
        print("Invalid Selection")

def reset_motor_fault(engine, engine_lock):

    with engine_lock:
        engine.controller.request_reset()

def adjust_load(engine, engine_lock,event_queue,session):

    try:
        load = float(session.prompt("\nEnter mechanical load (Nm): "))
        

        with engine_lock:
            engine.controller.set_load(load)

    except ValueError:
        print("INVALID INPUT: Please enter a numerical value.")


def display_event(event_queue):
    while not event_queue.empty():
        message = event_queue.get_nowait()
        print(f"\n{message}")

def run_event_display(event_queue, stop_event):
    while not stop_event.is_set():
        try:
            message = event_queue.get(timeout = 0.1)
            print(f"\n{message}")
        except queue.Empty:
            continue

        

def main():
    engine = SimulationEngine()
    engine_lock = threading.Lock()
    event_queue = queue.Queue()
    engine.controller.event_queue = event_queue
    session = PromptSession()

    stop_event = threading.Event()

    simulation_thread = threading.Thread(
        target = run_simulation,
        args = (engine, stop_event,engine_lock),
        daemon = True
    )

    simulation_thread.start()

    event_thread = threading.Thread(
    target=run_event_display,
    args=(event_queue, stop_event),
    daemon=True
    )

    event_thread.start()

    print("\n========================================")
    print("   INDUSTRIAL MOTOR SIMULATION SYSTEM")
    print("========================================")

    print(f"Motor Status : {engine.controller.get_status()}")

    with patch_stdout():
        while True:
            #
            display_menu(engine)

            choice = session.prompt("Enter your choice : ").strip()
            #

            if choice == "1":
                with engine_lock:
                    engine.controller.start_motor()

            elif choice == "2":
                with engine_lock:
                    engine.controller.stop_motor()

            elif choice == "3":
                inject_fault_menu(engine,engine_lock,event_queue,session)

            elif choice == "4":
                repair_fault_menu(engine,engine_lock,event_queue,session)

            elif choice == "5":
                reset_motor_fault(engine, engine_lock)

            elif choice == "6":
                adjust_load(engine, engine_lock,event_queue,session)

            elif choice == "7":
                display_status(engine,engine_lock)

            elif choice == "8":
                print("\nExiting simulation...")

                stop_event.set()
                simulation_thread.join()
                break

            else:
                print("\nEnter correct choice !")

if __name__ == "__main__":
    main()