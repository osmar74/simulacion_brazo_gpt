from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api", tags=["simulation"])


class SimulationRequest(BaseModel):
    base: float = Field(..., ge=-180, le=180)
    shoulder: float = Field(..., ge=0, le=135)
    elbow: float = Field(..., ge=-90, le=90)
    wrist: float = Field(..., ge=-180, le=180)


class SimulationResponse(BaseModel):
    message: str
    joints: dict[str, float]


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.get("/config")
def get_simulation_config():
    return {
        "title": "Simulador de Brazo Robótico",
        "joints": [
            {
                "key": "base",
                "label": "BASE",
                "axis": "Eje Y",
                "min": -180,
                "max": 180,
                "step": 1,
                "value": 100,
                "color": "#00F7A5"
            },
            {
                "key": "shoulder",
                "label": "HOMBRO",
                "axis": "Eje Z",
                "min": 0,
                "max": 135,
                "step": 1,
                "value": 20,
                "color": "#00D9FF"
            },
            {
                "key": "elbow",
                "label": "CODO",
                "axis": "Eje X",
                "min": -90,
                "max": 90,
                "step": 1,
                "value": 30,
                "color": "#FF8A3D"
            },
            {
                "key": "wrist",
                "label": "MUÑECA",
                "axis": "Eje Y",
                "min": -180,
                "max": 180,
                "step": 1,
                "value": -170,
                "color": "#B388FF"
            }
        ]
    }


@router.post("/simulate", response_model=SimulationResponse)
def simulate_arm(data: SimulationRequest):
    return {
        "message": "Conexión frontend-backend lista. La cinemática se implementará en el siguiente paso.",
        "joints": data.model_dump()
    }