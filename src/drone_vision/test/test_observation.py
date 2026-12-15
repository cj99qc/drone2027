from types import SimpleNamespace

from drone_vision.qr_detector import build_observation, normalized_box


def test_centered_box_has_zero_normalized_error():
    box = normalized_box([[40, 30], [60, 30], [60, 50], [40, 50]], 100, 80)
    assert box['center_px'] == [50.0, 40.0]
    assert box['center_norm'] == [0.0, 0.0]
    assert box['size_norm'] == [0.2, 0.25]


def test_observation_marks_specific_target_presence():
    stamp = SimpleNamespace(sec=4, nanosec=25)
    items = [{'payload': 'target-a', 'center_norm': [0.1, -0.2]}]
    found = build_observation(stamp, 'camera_optical_frame', 640, 480, items, 'target-a')
    missing = build_observation(stamp, 'camera_optical_frame', 640, 480, items, 'target-b')
    assert found['target_visible'] is True
    assert missing['target_visible'] is False
    assert found['frame_id'] == 'camera_optical_frame'


def test_empty_detection_is_explicitly_not_visible():
    stamp = SimpleNamespace(sec=0, nanosec=0)
    result = build_observation(stamp, 'camera_optical_frame', 640, 480, [])
    assert result['target_visible'] is False
    assert result['detections'] == []
