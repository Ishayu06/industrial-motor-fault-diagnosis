from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from simulation.engine.simulation_engine import SimulationEngine
from simulation.engine.command_handler import CommandHandler
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from contextlib import asynccontextmanager
import threading

@asynccontextmanager
async def lifespan(app: FastAPI):
    async def simulation_loop():
        while True:
            with engine_lock:
                for _ in range(100):
                    engine.step()

            await asyncio.sleep(0.01)

    task = asyncio.create_task(simulation_loop())

    yield

    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title = "Industrial Motor Monitoring System",
    description = "Backend API for motor simulation and monitoring",
    version = "1.0.0",
    lifespan = lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SimulationEngine()
handler = CommandHandler(engine)
engine_lock = threading.Lock()

class LoadRequest(BaseModel):
    load_torque: float

class FaultRequest(BaseModel):
    fault_name: str

class RepairRequest(BaseModel):
    fault_name: str

@app.get("/")
def home():
    return{
        "message" : "Industrial Motor Monitoring System Online",
        "status" : "ACTIVE"
    }

@app.get("/motor/status")
def get_motor_status():
    with engine_lock:
        return engine.get_telemetry()

@app.post("/motor/start")
def start_motor():
    with engine_lock :
        result = handler.execute("START_MOTOR")
        return{"success" : result}

@app.post("/motor/stop")
def stop_motor():
    with engine_lock:
        result = handler.execute("STOP_MOTOR")
        return{"success" : result}

@app.post("/motor/load")
def set_motor_load(request: LoadRequest):
    with engine_lock:
        result = handler.execute(
            "SET_LOAD",
            {"load_torque": request.load_torque}
        )
        return result


@app.post("/motor/fault")
def inject_motor_fault(request: FaultRequest):
    with engine_lock:
        result = handler.execute(
            "INJECT_FAULT",
            {"fault_name": request.fault_name}
        )
        return result


@app.post("/motor/repair")
def repair_motor_fault(request: RepairRequest):
    with engine_lock:
        result = handler.execute(
            "REPAIR_FAULT",
            {"fault_name": request.fault_name}
        )
        return result


@app.post("/motor/reset")
def reset_motor_fault():
    with engine_lock:
        result = handler.execute("RESET_FAULT")
        return {"success": result}

@app.websocket("/ws/telemetry")
async def telemetry_stream(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            with engine_lock:
                telemetry = engine.get_telemetry()

            await websocket.send_json(telemetry)

            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        print("Dashboard disconnected from telemetry stream.")