from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_api_health_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_config_returns_joints_segments_and_scene_controls():
    response = client.get("/api/config")

    assert response.status_code == 200

    data = response.json()

    assert "joints" in data
    assert "segments" in data
    assert "scene_controls" in data
    assert len(data["joints"]) >= 4
    assert len(data["segments"]) >= 4
    assert len(data["scene_controls"]) >= 3


def test_api_simulate_returns_scene_and_diagnostics():
    payload = {
        "base": 30,
        "shoulder": 25,
        "elbow": 15,
        "wrist": -20,
        "scene_yaw": 10,
        "scene_pitch": -15,
        "scene_scale": 28,
        "viewer_width": 1200,
        "viewer_height": 700
    }

    response = client.post("/api/simulate", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert "scene" in data
    assert "diagnostics" in data
    assert "end_effector" in data
    assert "viewer" in data

    assert "grid_lines" in data["scene"]
    assert "arm_lines" in data["scene"]
    assert "joint_points" in data["scene"]

    assert "angles" in data["diagnostics"]
    assert "scene_rotation" in data["diagnostics"]
    assert "joints_world" in data["diagnostics"]

    assert data["viewer"]["scale"] == 28
    assert data["viewer"]["scene_yaw"] == 10
    assert data["viewer"]["scene_pitch"] == -15