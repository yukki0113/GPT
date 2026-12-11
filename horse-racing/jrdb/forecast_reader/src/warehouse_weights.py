"""Read declared SED weight assets from the accepted Warehouse generation.

Carried weight and body weight are not carried by Analysis Lite, so the
weight axes (reader 1.1.0) join them from the same hash-bound Warehouse SED
assets that may already supply race conditions. Only key and weight columns
are projected here; finish, popularity and payout columns are never queried
from SED. Assets that are not declared in ``asset_paths`` are not read: the
affected rows keep missing weight values, which the trend aggregator reports
as explicit missing counts (PARTIAL), never as zeros.
"""
import hashlib
from pathlib import Path


def read_weights(manifest, assets, target_year):
    from data_storage.query import execute_query
    if manifest.get('artifact_type') != 'jrdb_normalized_warehouse_final_generation' or manifest.get('status') != 'PASS':
        raise ValueError('INVALID_REQUEST: unaccepted Warehouse manifest')
    weights, audits = {}, []
    years_seen = set()
    for asset in manifest['assets']:
        if asset.get('family') != 'sed' or asset['relative_path'] not in assets:
            continue
        year = int(asset['year'])
        if not target_year - 10 <= year < target_year:
            continue
        path = Path(assets[asset['relative_path']])
        if path.stat().st_size != asset['size_bytes'] or hashlib.sha256(path.read_bytes()).hexdigest() != asset['sha256']:
            raise ValueError('HASH_MISMATCH')
        columns, values = execute_query(path, 'SELECT race_key_raw, horse_no, blood_registration_no, carried_weight_tenths, body_weight_kg FROM data')
        if len(values) != asset['row_count']:
            raise ValueError('SOURCE_CHANGED: SED row count')
        for values_row in values:
            row = dict(zip(columns, values_row))
            carried = row['carried_weight_tenths']
            body = row['body_weight_kg']
            entry = {'carried_weight_kg': carried / 10 if carried is not None else None,
                     'body_weight_kg': body if body not in (None, 0) else None,
                     'horse_id': row['blood_registration_no']}
            key = (row['race_key_raw'], row['horse_no'])
            if key in weights and weights[key] != entry:
                raise ValueError('DUPLICATE_RACE_OR_RUN: conflicting SED weights')
            weights[key] = entry
        audits.append({'year': asset['year'], 'sha256': asset['sha256'], 'rows': len(values),
                       'relative_path': asset['relative_path']})
        years_seen.add(year)
    missing_years = sorted(set(range(target_year - 10, target_year)) - years_seen)
    return weights, {'assets': audits, 'years_present': sorted(years_seen),
                     'years_missing': missing_years, 'entries': len(weights)}


def join_weights(rows, weights):
    """Attach carried/body weight to history rows by (race_key, horse_no).

    The SED blood registration number must agree with the row's horse_id when
    both are present; a disagreement means the join key is wrong and fails
    closed. Rows without a SED entry keep no weight fields (explicit missing
    downstream). Returns the number of joined rows.
    """
    joined = 0
    for row in rows:
        entry = weights.get((row['race_key'], row.get('horse_no')))
        if entry is None:
            continue
        if row.get('horse_id') and entry['horse_id'] and str(row['horse_id']) != str(entry['horse_id']):
            raise ValueError('SOURCE_CHANGED: SED weight horse_id mismatch')
        row['carried_weight_kg'] = entry['carried_weight_kg']
        row['body_weight_kg'] = entry['body_weight_kg']
        joined += 1
    return joined
