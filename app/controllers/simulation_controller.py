from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.models import RoboticArm
from app.services import SimulationService

router = APIRouter(prefix="/api", tags=["simulation"])

robotic_arm = RoboticArm.create_default()
simulation_service = SimulationService(
    robotic_arm=robotic_arm,
    canvas_width=1200,
    canvas_height=700,
    scale=28.0
)


class SimulationRequest(BaseModel):
    base: float = Field(..., ge=-180, le=180)
    shoulder: float = Field(..., ge=0, le=135)
    elbow: float = Field(..., ge=-90, le=90)
    wrist: float = Field(..., ge=-180, le=180)


class SimulationResponse(BaseModel):
    message: str
    joints: dict[str, float]
    segments: list[dict]
    scene: dict
    end_effector: dict[str, float]


@router.get("/health")
def health_check():
    return {"status": "ok"}


@router.get("/config")
def get_simulation_config():
    return {
        "title": "Simulador de Brazo Robótico",
        "joints": robotic_arm.get_joint_config(),
        "segments": robotic_arm.get_segments_config(),
        "initial_state": robotic_arm.get_initial_state(),
        "viewer": {
            "width": 1200,
            "height": 700,
            "scale": 28.0
        }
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
    simulation_result = simulation_service.build_scene(raw_state)

    return {
        "message": "Cinemática y proyección calculadas completamente en Python.",
        "joints": simulation_result["state"],
        "segments": robotic_arm.get_segments_config(),
        "scene": simulation_result["scene"],
        "end_effector": simulation_result["end_effector"]
    }