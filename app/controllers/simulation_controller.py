from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.models import RoboticArm

router = APIRouter(prefix="/api", tags=["simulation"])
robotic_arm = RoboticArm.create_default()


class SimulationRequest(BaseModel):
    base: float = Field(..., ge=-180, le=180)
    shoulder: float = Field(..., ge=0, le=135)
    elbow: float = Field(..., ge=-90, le=90)
    wrist: float = Field(..., ge=-180, le=180)


class SimulationResponse(BaseModel):
    message: str
    joints: dict[str, float]
    segments: list[dict]


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.get("/config")
def get_simulation_config():
    return {
        "title": "Simulador de Brazo Robótico",
        "joints": robotic_arm.get_joint_config(),
        "segments": robotic_arm.get_segments_config(),
        "initial_state": robotic_arm.get_initial_state()
    }


@router.get("/model-info")
def get_model_info():
    return {
        "joint_count": len(robotic_arm.joints),
        "segment_count": len(robotic_arm.segments),
        "joints": robotic_arm.get_joint_config(),
        "segments": robotic_arm.get_segments_config()
    }


@router.post("/simulate", response_model=SimulationResponse)
def simulate_arm(data: SimulationRequest):
    raw_state = data.model_dump()
    clamped_state = robotic_arm.clamp_state(raw_state)

    return {
        "message": "Modelos orientados a objetos listos. La cinemática se implementará en el siguiente paso.",
        "joints": clamped_state,
        "segments": robotic_arm.get_segments_config()
    }