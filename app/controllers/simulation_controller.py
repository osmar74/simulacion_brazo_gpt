from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.models import RoboticArm
from app.services import SimulationService

router = APIRouter(prefix="/api", tags=["simulation"])

robotic_arm = RoboticArm.create_default()
simulation_service = SimulationService(
    robotic_arm=robotic_arm,
    default_scale=28.0
)


class SimulationRequest(BaseModel):
    base: float = Field(..., ge=-180, le=180)
    shoulder: float = Field(..., ge=0, le=135)
    elbow: float = Field(..., ge=-90, le=90)
    wrist: float = Field(..., ge=-180, le=180)
    scene_yaw: float = Field(default=0, ge=-180, le=180)
    scene_pitch: float = Field(default=0, ge=-70, le=70)
    scene_scale: float = Field(default=28.0, ge=16.0, le=40.0)
    viewer_width: int = Field(default=1200, ge=500, le=2400)
    viewer_height: int = Field(default=700, ge=350, le=1600)


class SimulationResponse(BaseModel):
    message: str
    joints: dict[str, float]
    segments: list[dict]
    scene: dict
    end_effector: dict[str, float]
    viewer: dict
    diagnostics: dict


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
        "scene_controls": [
            {
                "key": "scene_yaw",
                "label": "ESCENA - GIRO",
                "axis": "Vista",
                "min": -180,
                "max": 180,
                "step": 1,
                "value": 0,
                "color": "#36A3FF"
            },
            {
                "key": "scene_pitch",
                "label": "ESCENA - INCLINACIÓN",
                "axis": "Vista",
                "min": -70,
                "max": 70,
                "step": 1,
                "value": 0,
                "color": "#FF4D6D"
            },
            {
                "key": "scene_scale",
                "label": "ESCENA - ESCALA",
                "axis": "Zoom",
                "min": 16,
                "max": 40,
                "step": 1,
                "value": 28,
                "color": "#00F7A5"
            }
        ],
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
    joint_state = {
        "base": data.base,
        "shoulder": data.shoulder,
        "elbow": data.elbow,
        "wrist": data.wrist
    }

    simulation_result = simulation_service.build_scene(
        state=joint_state,
        canvas_width=data.viewer_width,
        canvas_height=data.viewer_height,
        scale=data.scene_scale,
        scene_yaw_deg=data.scene_yaw,
        scene_pitch_deg=data.scene_pitch
    )

    return {
        "message": "Cinemática, proyección y diagnóstico calculados completamente en Python.",
        "joints": simulation_result["state"],
        "segments": robotic_arm.get_segments_config(),
        "scene": simulation_result["scene"],
        "end_effector": simulation_result["end_effector"],
        "viewer": simulation_result["viewer"],
        "diagnostics": simulation_result["diagnostics"]
    }