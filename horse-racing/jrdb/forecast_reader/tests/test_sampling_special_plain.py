"""S4/S5 special-race (suffix 5) versus plain-race (suffix '') sampling."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sampling_special_plain", ROOT / "src/sampling.py")
sampling = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sampling)
RULES = json.loads((ROOT / "config/sampling_rules_v1.json").read_text())

TARGET = {
    "date": "2026-12-12",
    "name": "赤穂特別",
    "venue": "09",
    "surface": "2",
    "distance": 2000,
    "race_class": "10:5",
    "eligibility": "13:103",
    "course": "1:1",
    "weight_rule": "4",
}


def race(key, race_class, *, date="2023-12-16", name=None, **overrides):
    row = {**TARGET, "date": date, "race_key": key, "race_class": race_class}
    row["name"] = name
    row.update(overrides)
    return row


def stage(result, name):
    return next(item for item in result["stages"] if item["stage"] == name)


def test_config_stage_order_is_s1_through_s5():
    assert [item["name"] for item in RULES["stages"]] == ["S1", "S2", "S3", "S4", "S5"]
    assert RULES["stages"][3]["days"] == 21
    assert RULES["stages"][3]["relax_class_special_plain"] is True
    assert RULES["stages"][4]["days"] == 42
    assert RULES["stages"][4].get("relax_class_special_plain", False) is False


@pytest.mark.parametrize("target_class,candidate_class", [
    ("10:5", "10:"),
    ("10:", "10:5"),
])
def test_special_plain_suffix_is_first_selected_at_s4(target_class, candidate_class):
    target = {**TARGET, "race_class": target_class}
    result = sampling.select(target, [race("candidate", candidate_class)], RULES)
    assert [stage(result, name)["added_count"] for name in ("S1", "S2", "S3")] == [0, 0, 0]
    assert stage(result, "S4")["added_count"] == 1
    assert result["selected_stage"] == "S4"
    assert result["supplement_race_keys"] == ["candidate"]
    decision = next(item for item in stage(result, "S4")["candidates"]
                    if item["race_key"] == "candidate")
    assert decision["class_special_plain_equivalence_applied"] is True


@pytest.mark.parametrize("candidate_class", ["10:1", "10:2", "10:3", "10:L", "10:6", "16:"])
def test_other_grade_suffix_differences_are_never_selected(candidate_class):
    result = sampling.select(TARGET, [race("candidate", candidate_class)], RULES)
    assert result["total_selected"] == 0
    assert result["supplement_race_keys"] == []
    assert all(item["added_count"] == 0 for item in result["stages"])


def test_special_plain_is_not_relaxed_at_s5_beyond_21_days():
    candidate = race("candidate", "10:", date="2020-11-08")
    result = sampling.select(TARGET, [candidate], RULES)
    assert stage(result, "S4")["added_count"] == 0
    assert stage(result, "S5")["added_count"] == 0
    assert result["total_selected"] == 0


def test_special_plain_does_not_cross_class_code_or_unknown_values():
    rows = [
        race("different-code", "16:"),
        race("unknown-code", "UNKNOWN_CLASS"),
        race("unknown-suffix", "10:UNKNOWN"),
    ]
    result = sampling.select(TARGET, rows, RULES)
    assert result["total_selected"] == 0
