"""Pure evidence bundle builder for independently validated normalized history."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from contract_validator import validate_evidence, validate_nested

from sampling import select
from trend_aggregator import aggregate, AXES, carried_band


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def build(target, races, rows, runners, rules, reference_rows=None):
    selected = select(target, races, rules)
    cohort_keys = [(r['race_key'], r['horse_id']) for r in rows]
    if len(cohort_keys) != len(set(cohort_keys)):
        raise ValueError('DUPLICATE_RACE_OR_RUN')
    references = rows if reference_rows is None else reference_rows
    keys = [(r['race_key'], r['horse_id']) for r in references]
    if len(keys) != len(set(keys)):
        raise ValueError('DUPLICATE_RACE_OR_RUN')
    if any(r['race_date'] >= target['date'] for r in rows):
        raise ValueError('FUTURE_LEAK')
    if any(str(r['race_date']) >= target['date'] for r in references):
        raise ValueError('FUTURE_LEAK')
    by_key = {(r['race_key'], r['horse_id']): r for r in references}
    start_year = int(target['date'][:4]) - 10
    history_pool = [r for r in rows if start_year <= int(str(r['race_date'])[:4]) < int(target['date'][:4])]
    selected_keys = set(selected['exact_race_keys']) | set(selected['supplement_race_keys'])
    cohort = [r for r in history_pool if r['race_key'] in selected_keys]
    joined = 0
    requested = 0
    prepared = []
    for row in cohort:
        requested += bool(row.get('prev_race_key_1'))
        item = dict(row)
        previous = by_key.get((row.get('prev_race_key_1'), row['horse_id']))
        if previous:
            joined += 1
            if previous['race_date'] >= row['race_date']:
                raise ValueError('FUTURE_LEAK')
            item['previous_distance'] = previous.get('distance')
            item['previous_class'] = previous.get('race_class')
        prepared.append(item)
    trends = {}
    for label, key_field in [('exact_only', 'exact_race_keys'), ('supplement_only', 'supplement_race_keys')]:
        subset = [r for r in prepared if r['race_key'] in selected[key_field]]
        trends[label] = aggregate(subset)
    for runner in runners:
        previous = runner.get('previous_run') or {}
        values = {'popularity': runner.get('pre_race_popularity'), 'age': runner.get('age'), 'sire': runner.get('sire_name'), 'frame': runner.get('frame'), 'running_style': runner.get('running_style_code'),
                  'jockey': runner.get('jockey'), 'previous_distance': previous.get('distance_m'),
                  'previous_class': previous.get('normalized_class'),
                  'carried_weight': carried_band(runner.get('carried_weight_kg')),
                  'body_weight': None}
        runner['trend_matches'] = []
        for axis in AXES:
            value = values.get(axis)
            groups = trends['exact_only'][axis]['groups']
            observed = [g for g in groups if str(value) == g['group']]
            runner['trend_matches'].append({'dimension': axis, 'result': 'unknown' if value is None or not groups else ('match' if observed else 'mismatch'),
                                           'reason': ('pre_race_popularity_unavailable_final_popularity_forbidden' if axis == 'popularity' else ('previous_class_mapping_unverified' if axis == 'previous_class' else ('race_day_body_weight_unavailable_pre_race' if axis == 'body_weight' else 'pre_race_value_missing'))) if value is None else ('historical_groups_missing' if not groups else None),
                                           'membership_only': True, 'interpretation': 'same-value historical group, not favorable-trend suitability; inspect starts/finishes evidence', 'evidence': observed})
        runner['data_coverage'] = {'previous_run': 'available' if runner.get('previous_run') else 'missing'}
    represented = {r['race_key'] for r in prepared}
    incomplete = bool((set(selected['exact_race_keys']) | set(selected['supplement_race_keys'])) - represented) or any(axis['missing_count'] for table in trends.values() for axis in table.values())
    missing_previous = any(not r.get('previous_run') for r in runners)
    present_years = sorted({int(str(r['race_date'])[:4]) for r in history_pool})
    missing_years = sorted(set(range(start_year, int(target['date'][:4]))) - set(present_years))
    incomplete = incomplete or bool(missing_years) or requested > joined
    status = 'PARTIAL' if incomplete or missing_previous or selected['failure_code'] or not selected['exact_count'] else 'PASS'
    return {'schema_version': 'forecast-evidence.v1', 'status': status, 'target': target,
            'history_coverage': {'years_present': present_years, 'years_missing': missing_years, 'history_pool_starts': len(history_pool), 'history_pool_races': len({r['race_key'] for r in history_pool}), 'cohort_starts': len(cohort), 'cohort_races': len({r['race_key'] for r in cohort}), 'reference_rows': len(references), 'previous_requested': requested, 'previous_joined': joined, 'previous_missing': requested - joined},
            'sampling': selected, 'trends': trends, 'runners': runners,
            'gate_status': {'A': 'PASS' if not selected['failure_code'] else 'PARTIAL',
                            'B': 'PARTIAL' if incomplete or not selected['exact_count'] else 'PASS', 'C': 'PARTIAL' if missing_previous else 'PASS'},
            'limitations': ['Runner comparisons describe observed groups and do not estimate outcomes.']}


def code_hash():
    root = Path(__file__).resolve().parent.parent
    files = list((root / 'src').glob('*.py')) + list((root / 'config').glob('*.json')) + [root / 'forecast_reader_runner.py']
    payload = b''.join(str(p.relative_to(root)).encode() + b'\0' + p.read_bytes() + b'\0' for p in sorted(files))
    return hashlib.sha256(payload).hexdigest()


def publish(output_dir, request, evidence, sampling_audit, source_audit):
    validate_evidence(evidence)
    validate_nested(source_audit)
    validate_nested(sampling_audit)
    request_hash = hashlib.sha256(canonical(request)).hexdigest()
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    destination = root / request_hash
    if destination.exists():
        expected = {'forecast_evidence.json': evidence, 'sampling_audit.json': sampling_audit, 'source_audit.json': source_audit}
        if json.loads((destination / 'manifest.json').read_text()).get('code_sha256') == code_hash() and all((destination / name).is_file() and (destination / name).read_bytes() == canonical(value) for name,value in expected.items()):
            return destination
        raise ValueError('SOURCE_CHANGED: output exists')
    with tempfile.TemporaryDirectory(dir=root) as scratch:
        stage = Path(scratch) / 'bundle'
        stage.mkdir()
        files = {'forecast_evidence.json': evidence, 'sampling_audit.json': sampling_audit, 'source_audit.json': source_audit}
        hashes = {}
        for name, value in files.items():
            content = canonical(value)
            (stage / name).write_bytes(content)
            hashes[name] = hashlib.sha256(content).hexdigest()
        (stage / 'manifest.json').write_bytes(canonical({'request_sha256': request_hash, 'outputs': hashes, 'reader_version': '1.2.0', 'code_sha256': code_hash()}))
        os.rename(stage, destination)
    return destination
