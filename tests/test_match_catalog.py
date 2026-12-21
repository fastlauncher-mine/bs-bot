import json

from scripts.validate_match_catalog import validate


def test_catalog_is_100_unique_records(tmp_path):
    catalog = tmp_path / "catalog.json"
    matches = []
    for index in range(100):
        matches.append({
            "id": f"m{index}",
            "match_id": f"m{index}",
            "date": "2026-01-01",
            "event": "event",
            "team_a": f"team{index}",
            "team_b": "opponent",
            "score": "3:1",
            "result_source": "https://example.test/results",
            "video_status": "vod_not_linked_in_result_listing",
            "vod_url": None,
        })
    catalog.write_text(json.dumps({"matches": matches}), encoding="utf-8")
    report = validate(catalog)
    assert report["valid"]
    assert report["catalog_matches"] == 100
    assert report["matches_without_direct_vod_links"] == 100


def test_catalog_rejects_duplicate_ids(tmp_path):
    catalog = tmp_path / "catalog.json"
    item = {
        "id": "same", "match_id": "same", "date": "2026-01-01", "event": "event",
        "team_a": "a", "team_b": "b", "score": "3:1",
        "result_source": "https://example.test/results",
    }
    catalog.write_text(json.dumps({"matches": [item, item]}), encoding="utf-8")
    report = validate(catalog, expected=2)
    assert not report["valid"]
    assert any("duplicate match_id" in error for error in report["errors"])
