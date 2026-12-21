import json

from scripts.audit_annotations import audit


def test_audit_counts_only_labeled_matches(tmp_path):
    data = tmp_path / "annotations.jsonl"
    rows = [
        {"match_id": "m1", "timestamp_seconds": 1, "health": 80, "enemy_health": 60,
         "distance": 3, "ammo": 2, "super_charge": 50, "in_danger": False,
         "obstacle_near": True, "action": "ATTACK"},
        {"match_id": "m2", "timestamp_seconds": 1, "health": 20, "enemy_health": 90,
         "distance": 1, "ammo": 1, "super_charge": 100, "in_danger": True,
         "obstacle_near": False, "action": "RETREAT"},
    ]
    data.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    report = audit(data)
    assert report["annotation_rows"] == 2
    assert report["unique_matches"] == 2
    assert report["remaining_to_minimum"] == 2998
    assert report["action_counts"] == {"ATTACK": 1, "RETREAT": 1}
    assert report["ready_for_training"]


def test_audit_detects_duplicate_match_timestamp(tmp_path):
    data = tmp_path / "annotations.jsonl"
    row = {"match_id": "m1", "timestamp_seconds": 1, "health": 80, "enemy_health": 60,
           "distance": 3, "ammo": 2, "super_charge": 50, "in_danger": False,
           "obstacle_near": True, "action": "ATTACK"}
    data.write_text(json.dumps(row) + "\n" + json.dumps(row), encoding="utf-8")
    report = audit(data)
    assert any("duplicate" in error for error in report["errors"])
    assert not report["ready_for_training"]
