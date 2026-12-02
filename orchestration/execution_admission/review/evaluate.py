"""Offline review comparison. Scores describe evidence, never execution authority."""
import argparse
import json
from pathlib import Path

DIMENSIONS = {
    'contract': 15, 'authority': 15, 'ownership': 15, 'inputs': 10,
    'recovery': 10, 'privacy': 10, 'verification': 15, 'delivery': 10,
}
GATES = {'authentic_observations', 'atomic_lease', 'launch_enforcement',
         'receiver_acknowledgement', 'exact_head_review'}


def evaluate(candidate):
    if set(candidate) != {'name', 'revision', 'dimensions', 'gates'}:
        raise ValueError('candidate fields must be exact')
    if not isinstance(candidate['name'], str) or not candidate['name'].strip():
        raise ValueError('name required')
    revision = candidate['revision']
    if not isinstance(revision, str) or len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise ValueError('exact revision required')
    dimensions = candidate['dimensions']
    if not isinstance(dimensions, dict) or set(dimensions) != set(DIMENSIONS):
        raise ValueError('all rubric dimensions required')
    known_weight = points = 0
    for name, weight in DIMENSIONS.items():
        row = dimensions[name]
        if not isinstance(row, dict) or set(row) != {'score', 'basis', 'evidence'}:
            raise ValueError('score, basis and evidence required')
        score = row['score']
        if not isinstance(row['basis'], str) or not row['basis'].strip():
            raise ValueError('basis required even for unknowns')
        if not isinstance(row['evidence'], list) or any(not isinstance(e, str) or not e.strip() for e in row['evidence']):
            raise ValueError('evidence must be nonempty references')
        if score is not None:
            if type(score) is not int or not 0 <= score <= 4:
                raise ValueError('score must be integer 0..4 or null')
            if not row['evidence']:
                raise ValueError('known score requires evidence')
            points += score * weight / 4
            known_weight += weight
    gates = candidate['gates']
    if not isinstance(gates, dict) or set(gates) != GATES:
        raise ValueError('all hard gates required')
    blockers = []
    for name, row in gates.items():
        if not isinstance(row, dict) or set(row) != {'status', 'evidence', 'revision'}:
            raise ValueError('gate fields must be exact')
        if row['status'] not in ('pass', 'fail', 'unknown'):
            raise ValueError('invalid gate status')
        if not isinstance(row['evidence'], list) or any(not isinstance(e, str) or not e.strip() for e in row['evidence']):
            raise ValueError('invalid gate evidence')
        if row['status'] == 'pass' and (not row['evidence'] or row['revision'] != revision):
            raise ValueError('gate pass requires evidence at exact candidate revision')
        if row['status'] != 'pass':
            blockers.append(name)
    return {
        'name': candidate['name'], 'revision': revision,
        'assessed_score_100': round(points * 100 / known_weight, 2) if known_weight else None,
        'assessment_coverage_percent': known_weight,
        'whole_rubric_bounds_100': [round(points, 2), round(points + 100 - known_weight, 2)],
        'blocking_gates': sorted(blockers),
        'declared_gates_complete': not blockers,
        'evidence_authenticated': False, 'execution_authorized': False,
    }


def compare(candidates):
    if not candidates:
        raise ValueError('at least one candidate required')
    results = [evaluate(c) for c in candidates]
    if len({r['name'] for r in results}) != len(results):
        raise ValueError('duplicate candidate name')
    # Preserve input order: a high partial score must not silently win a ranking.
    return {'rubric': 'admission-review@1', 'results': results,
            'automatic_winner': None, 'decision_requires_owner_review': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assessment', type=Path)
    args = parser.parse_args()
    document = json.loads(args.assessment.read_text(encoding='utf-8'))
    print(json.dumps(compare(document['candidates']), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
