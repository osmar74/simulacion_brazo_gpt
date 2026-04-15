from app.models import RoboticArm
from app.services.kinematics_service import KinematicsService


def test_calculate_joint_positions_returns_expected_keys():
    robotic_arm = RoboticArm.create_default()
    service = KinematicsService(robotic_arm)

    state = {
        "base": 0,
        "shoulder": 20,
        "elbow": 30,
        "wrist": -10
    }

    positions = service.calculate_joint_positions(state)

    expected_keys = {
        "base_origin",
        "shoulder_joint",
        "elbow_joint",
        "wrist_joint",
        "tool_tip"
    }

    assert set(positions.keys()) == expected_keys


def test_shoulder_joint_height_matches_base_segment_length():
    robotic_arm = RoboticArm.create_default()
    service = KinematicsService(robotic_arm)

    state = {
        "base": 0,
        "shoulder": 0,
        "elbow": 0,
        "wrist": 0
    }

    positions = service.calculate_joint_positions(state)
    base_height = robotic_arm.segments[0].length

    assert positions["shoulder_joint"].x == 0.0
    assert positions["shoulder_joint"].y == 0.0
    assert positions["shoulder_joint"].z == base_height


def test_clamped_angles_still_generate_valid_positions():
    robotic_arm = RoboticArm.create_default()
    service = KinematicsService(robotic_arm)

    state = {
        "base": 999,
        "shoulder": 999,
        "elbow": -999,
        "wrist": 999
    }

    positions = service.calculate_joint_positions(state)

    assert positions["tool_tip"] is not None
    assert isinstance(positions["tool_tip"].x, float)
    assert isinstance(positions["tool_tip"].y, float)
    assert isinstance(positions["tool_tip"].z, float)