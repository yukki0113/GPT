"""Deterministic descriptive frequency tables for validated historical rows."""
from collections import defaultdict

AXES = {"popularity": "final_win_popularity", "frame": "frame_no", "running_style": "running_style",
        "age": "age", "sire": "sire_name", "jockey": "jockey_name",
        "previous_distance": "previous_distance", "previous_class": "previous_class",
        "carried_weight": "carried_weight_kg", "body_weight": "body_weight_kg"}

# Weight axes (added in reader 1.1.0). Band definitions are identical to the
# dialogue-forecast axes module: carried weight is a discrete 0.5 kg value, so
# each value is one band; body weight uses 10 kg bands. A stored body weight
# of 0 kg is not a measurement (cancelled / unmeasured) and is missing.
CARRIED_BANDS = ["52.0以下"] + [f"{v / 10:.1f}" for v in range(525, 601, 5)] + ["60.0超"]
BODY_BANDS = ["400未満"] + [f"{lo}-{lo + 9}" for lo in range(400, 550, 10)] + ["550以上"]


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def carried_band(value):
    """Band label for a carried weight in kg, or None when missing/invalid."""
    if not _is_number(value):
        return None
    weight = float(value)
    if abs(weight * 2 - round(weight * 2)) > 1e-9:
        return None
    if weight <= 52.0:
        return "52.0以下"
    if weight > 60.0:
        return "60.0超"
    return f"{weight:.1f}"


def body_band(value):
    """Band label for a body weight in kg, or None when missing/unmeasured."""
    if not _is_number(value) or value <= 0:
        return None
    if value < 400:
        return "400未満"
    if value >= 550:
        return "550以上"
    low = (int(value) // 10) * 10
    return f"{low}-{low + 9}"


BANDED = {"carried_weight": (carried_band, CARRIED_BANDS), "body_weight": (body_band, BODY_BANDS)}


def aggregate(rows):
    output = {}
    for axis, field in AXES.items():
        groups = defaultdict(lambda: {"starts": 0, "finishes": [0, 0, 0, 0], "race_keys": set()})
        missing = 0
        banded = BANDED.get(axis)
        for row in rows:
            value, finish = row.get(field), row.get("finish")
            if not isinstance(finish, int) or finish < 1:
                missing += 1
                continue
            if banded is not None:
                value = banded[0](value)
                if value is None:
                    missing += 1
                    continue
            elif value in (None, ""):
                missing += 1
                continue
            group = groups[str(value)]
            group["starts"] += 1
            group["finishes"][finish - 1 if finish <= 3 else 3] += 1
            group["race_keys"].add(row["race_key"])
        if banded is not None:
            order = {label: index for index, label in enumerate(banded[1])}
            items = sorted(groups.items(), key=lambda item: order[item[0]])
        else:
            items = sorted(groups.items())
        output[axis] = {"groups": [{"group": key, "starts": value["starts"],
                                    "finishes": value["finishes"], "top3": sum(value["finishes"][:3]),
                                    "race_keys": sorted(value["race_keys"])}
                                   for key, value in items],
                        "missing_count": missing,
                        "missing_reason": "value_or_finish_missing" if missing else None}
    return output
