import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from trend_aggregator import aggregate, carried_band, body_band, AXES
from warehouse_weights import join_weights


def test_band_definitions_match_dialogue_axes():
    assert carried_band(52.0) == "52.0以下"
    assert carried_band(47.0) == "52.0以下"
    assert carried_band(52.5) == "52.5"
    assert carried_band(57.0) == "57.0"
    assert carried_band(60.0) == "60.0"
    assert carried_band(60.5) == "60.0超"
    assert carried_band(None) is None
    assert carried_band(57.3) is None  # not a 0.5 kg step: explicit missing
    assert body_band(399) == "400未満"
    assert body_band(400) == "400-409"
    assert body_band(512) == "510-519"
    assert body_band(549) == "540-549"
    assert body_band(550) == "550以上"
    assert body_band(0) is None  # 0 kg is not a measurement
    assert body_band(None) is None


def _row(finish, carried, body, key="r1"):
    return {"race_key": key, "horse_id": "h", "finish": finish,
            "final_win_popularity": 1, "frame_no": 1, "running_style": "2", "age": 4,
            "sire_name": "S", "jockey_name": "J", "previous_distance": 1800,
            "previous_class": "OP", "carried_weight_kg": carried, "body_weight_kg": body}


def test_weight_axes_aggregate_in_band_order_with_explicit_missing():
    rows = [_row(1, 57.0, 512), _row(3, 57.0, 512), _row(2, 58.0, 480),
            _row(0, 57.0, None),  # cancelled: not a start in any axis
            _row(1, None, 500)]   # carried missing only
    out = aggregate(rows)
    assert set(out) == set(AXES) and len(AXES) == 10
    carried = out["carried_weight"]
    assert [g["group"] for g in carried["groups"]] == ["57.0", "58.0"]
    assert carried["groups"][0]["starts"] == 2
    assert carried["groups"][0]["finishes"] == [1, 0, 1, 0]
    assert carried["missing_count"] == 2  # cancelled row + carried-missing row
    body = out["body_weight"]
    assert body["groups"][0]["group"] == "480-489"
    assert body["missing_count"] == 1  # cancelled row only (body value present on the carried-missing row counts)


def test_join_weights_and_horse_id_guard():
    rows = [{"race_key": "07255211", "horse_no": 1, "horse_id": "2018101234"},
            {"race_key": "07255211", "horse_no": 2, "horse_id": "2018109999"}]
    weights = {("07255211", 1): {"carried_weight_kg": 58.0, "body_weight_kg": 502,
                                 "horse_id": "2018101234"}}
    assert join_weights(rows, weights) == 1
    assert rows[0]["carried_weight_kg"] == 58.0 and rows[0]["body_weight_kg"] == 502
    assert "carried_weight_kg" not in rows[1]  # unjoined stays explicitly missing
    bad = {("07255211", 2): {"carried_weight_kg": 57.0, "body_weight_kg": 480,
                             "horse_id": "9999999999"}}
    with pytest.raises(ValueError, match="SOURCE_CHANGED"):
        join_weights(rows, bad)
