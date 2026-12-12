"""Pure sampling over already verified, normalized race conditions.

This module deliberately does not infer JRDB code mappings or acquire data.
An unknown condition never compares equal, even to another unknown condition.
"""
from __future__ import annotations

from datetime import date
import unicodedata

CORE = ("venue", "surface", "distance", "race_class", "course")
DETAIL = ("eligibility", "weight_rule")

# JRDB encodes ordinary open special races and listed open races separately.
# Treat only these open-class identities as equivalent for sampling. Retain
# the original codes in input, output and audit; graded races are not merged.
OPEN_CLASS_IDENTITIES = frozenset({"OP:5", "OP:6", "OP:L"})

# S4 may cross only the special-race/plain-race suffix boundary within
# one class code: grade suffix "5" (special) versus "" (plain). Graded and
# listed suffixes (1/2/3/L and every other value) are never crossed here.
# S5 is the former S4 (±42 days) and does not inherit this S4-only relaxation.
SPECIAL_PLAIN_SUFFIXES = frozenset({"5", ""})


def comparable_value(field: str, value):
    if field == "race_class" and value in OPEN_CLASS_IDENTITIES:
        return "OP:OPEN"
    return value


def special_plain_class_equivalent(target_value, candidate_value) -> bool:
    """Return True only for a 5 <-> '' suffix change in the same class code."""
    if not isinstance(target_value, str) or not isinstance(candidate_value, str):
        return False
    if ":" not in target_value or ":" not in candidate_value:
        return False
    target_code, target_suffix = target_value.rsplit(":", 1)
    candidate_code, candidate_suffix = candidate_value.rsplit(":", 1)
    if not target_code or target_code in ("UNKNOWN", "UNKNOWN_CLASS"):
        return False
    if target_code != candidate_code:
        return False
    return (target_suffix != candidate_suffix
            and {target_suffix, candidate_suffix} == SPECIAL_PLAIN_SUFFIXES)


def normalize_name(value: str) -> str:
    return "".join(unicodedata.normalize("NFKC", value).split())


def seasonal_distance(left: date, right: date) -> int:
    # A leap-year calendar retains February 29 and measures across New Year.
    a = date(2000, left.month, left.day).timetuple().tm_yday
    b = date(2000, right.month, right.day).timetuple().tm_yday
    d = abs(a - b)
    return min(d, 366 - d)


def _mismatches(target: dict, candidate: dict, fields: tuple[str, ...]) -> list[str]:
    return [key for key in fields if target.get(key) in (None, "", "UNKNOWN", "UNKNOWN_CLASS")
            or candidate.get(key) in (None, "", "UNKNOWN", "UNKNOWN_CLASS")
            or comparable_value(key, target[key]) != comparable_value(key, candidate[key])]


def select(target: dict, races: list[dict], rules: dict) -> dict:
    """Select exact and cumulatively add supplements through S1-S5 to ten races.

    race_key must be unique; inputs must already have confirmed class and
    eligibility semantics. The audit records every candidate and decision.
    """
    target_date = date.fromisoformat(target["date"])
    if not isinstance(target.get("name"), str) or not normalize_name(target["name"]):
        raise ValueError("UNKNOWN_CONDITION: name")
    if _mismatches(target, target, CORE + DETAIL):
        raise ValueError("UNKNOWN_CONDITION: target")
    if rules.get("schema_version") != "forecast-sampling-rules.v1":
        raise ValueError("INVALID_RULES")
    keys = [r.get("race_key") for r in races]
    if any(not isinstance(k, str) or not k for k in keys) or len(set(keys)) != len(keys):
        raise ValueError("DUPLICATE_RACE_OR_RUN")
    audit, eligible, exact = [], [], []
    for race in sorted(races, key=lambda r: r["race_key"]):
        d = date.fromisoformat(race["date"])
        in_period = target_date.year - 10 <= d.year < target_date.year
        mismatches = _mismatches(target, race, CORE + DETAIL)
        name_matches = bool(race.get("name")) and normalize_name(race["name"]) == normalize_name(target["name"])
        selected = in_period and name_matches and not mismatches
        audit.append({"race_key": race["race_key"], "in_period": in_period,
                      "name_match": name_matches, "condition_mismatches": mismatches,
                      "class_identity": race.get("race_class"),
                      "class_equivalence_applied": (
                          target.get("race_class") != race.get("race_class")
                          and comparable_value("race_class", target.get("race_class"))
                          == comparable_value("race_class", race.get("race_class"))),
                      "special_plain_class_equivalence": special_plain_class_equivalent(
                          target.get("race_class"), race.get("race_class")),
                      "exact_selected": selected})
        if in_period:
            eligible.append(race)
        if selected:
            exact.append(race["race_key"])
    stages, supplement, selected_stage = [], [], None
    chosen = set(exact)
    goal = rules.get("target_races", rules["exact_threshold"])
    for stage in rules["stages"] if len(chosen) < goal else []:
        decisions = []
        candidates = []
        relax = set(stage.get("relax_fields", []))
        if not relax <= {"weight_rule", "eligibility"}:
            raise ValueError("INVALID_RULES")
        relax_special_plain = stage.get("relax_class_special_plain", False)
        if not isinstance(relax_special_plain, bool):
            raise ValueError("INVALID_RULES")
        for race in eligible:
            days = seasonal_distance(target_date, date.fromisoformat(race["date"]))
            mismatches = _mismatches(target, race, CORE + DETAIL)
            special_plain_applied = bool(
                relax_special_plain and "race_class" in mismatches
                and special_plain_class_equivalent(target.get("race_class"), race.get("race_class")))
            reasons = []
            if race["race_key"] in chosen:
                reasons.append("already_selected")
            for field in mismatches:
                if field == "race_class" and special_plain_applied:
                    continue
                if field not in relax:
                    reasons.append("condition:" + field)
                elif race.get(field) in (None, "", "UNKNOWN", "UNKNOWN_CLASS"):
                    reasons.append("unknown:" + field)
            if days > stage["days"]:
                reasons.append("season_outside_window")
            decision = {"race_key": race["race_key"], "days": days,
                        "condition_mismatches": mismatches,
                        "class_special_plain_equivalence_applied": special_plain_applied,
                        "reasons": reasons, "selected": False}
            decisions.append(decision)
            if not reasons:
                candidates.append((len(mismatches), days, race["race_key"], race["date"][:4], decision))
        used_years = set()
        for _, _, key, year, decision in sorted(candidates):
            if len(chosen) >= goal:
                decision["reasons"].append("target_reached")
            elif rules.get("supplement_per_year") == 1 and year in used_years:
                decision["reasons"].append("year_representative")
            else:
                used_years.add(year)
                chosen.add(key)
                supplement.append(key)
                decision["selected"] = True
                selected_stage = stage["name"]
        stages.append({"stage": stage["name"], "candidates": decisions,
                       "added_count": sum(d["selected"] for d in decisions),
                       "cumulative_count": len(chosen)})
        if len(chosen) >= goal:
            break
    return {"exact_race_keys": sorted(exact), "exact_count": len(exact),
            "fallback_triggered": len(exact) < goal,
            "target_races": goal, "total_selected": len(chosen),
            "sample_shortfall": max(0, goal - len(chosen)),
            "selected_stage": selected_stage, "supplement_race_keys": sorted(supplement),
            "failure_code": "NO_ACCEPTABLE_SUPPLEMENT" if len(exact) < goal and not supplement else None,
            "candidates": audit, "stages": stages}


def needs_forecast_confirmation(selection: dict, rules: dict) -> bool:
    """Require user approval only when the verified sample is at most five.

    Sampling remains independent of the user-facing forecast gate. This helper
    must not override source-integrity, as-of leakage or PASS/PARTIAL checks.
    """
    count = selection["total_selected"]
    threshold = rules.get("forecast_confirmation_max_samples", 5)
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("INVALID_SAMPLE_COUNT")
    if not isinstance(threshold, int) or isinstance(threshold, bool) or threshold < 0:
        raise ValueError("INVALID_CONFIRMATION_THRESHOLD")
    return count <= threshold
