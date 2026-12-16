"""Validate the Earth catalogue against its schema and the local research corpus."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read(path):
    return path.read_text(encoding='utf-8')


def load(name):
    return json.loads(read(HERE / name))


def source_ids():
    historical = json.loads(read(ROOT / 'smac.json'))
    sources = {f'smac:{key}' for key in historical}
    for path in (ROOT / 'missing').glob('*.md'):
        for key in re.findall(r'^## ([A-Z][0-9]+) ·', read(path), re.MULTILINE):
            source = f'candidate:{key}'
            if source in sources:
                raise ValueError(f'Duplicate research ID: {source}')
            sources.add(source)
    return sources


ACTIONS = {'project', 'operation'}
CONDITIONS = {'knowledge', 'capability', 'institution'}
# Allowed endpoint kinds in this pilot, not a universal dependency matrix.
ENDPOINTS = {
    'requires': (ACTIONS, CONDITIONS),
    'alternative': (ACTIONS, CONDITIONS),
    'reserves': (ACTIONS, {'capability'}),
    'consumes': (ACTIONS, {'capability'}),
    'produces': (ACTIONS, {'knowledge', 'capability', 'operation'}),
    'retires': ({'project'}, {'capability'}),
    'improves': (CONDITIONS | ACTIONS, ACTIONS),
    'governs': ({'institution'}, ACTIONS),
    'measures': ({'operation'}, ACTIONS),
}


def check_schema(data, name):
    schema = load(name)
    Draft202012Validator.check_schema(schema)
    error = next(Draft202012Validator(schema).iter_errors(data), None)
    if error:
        raise ValueError(f'{error.json_path}: {error.message}')


def validate(catalogue):
    check_schema(catalogue, 'catalogue.schema.json')
    sources = source_ids()
    kinds = {}
    for item in catalogue['definitions']:
        key = item['id']
        if key in kinds:
            raise ValueError(f'Duplicate definition: {key}')
        kinds[key] = item['kind']
        unknown = set(item['sources']) - sources
        if unknown:
            raise ValueError(f'{key}: unknown sources {sorted(unknown)}')

    for index, edge in enumerate(catalogue['relationships']):
        start, verb = edge['from'], edge['type']
        label = f'relationships[{index}] {start} {verb}'
        origins, destinations = ENDPOINTS[verb]
        if start not in kinds:
            raise ValueError(f'{label}: unknown origin')
        if kinds[start] not in origins:
            raise ValueError(f'{label}: invalid origin kind {kinds[start]}')
        action = edge.get('target') if verb in {'improves', 'governs', 'measures'} else start
        if action in kinds and (kinds[action] == 'operation') != (edge['phase'] == 'operate'):
            raise ValueError(f'{label}: wrong phase for {action}')
        if verb == 'produces' and kinds[start] == 'project' and edge['phase'] != 'commission':
            raise ValueError(f'{label}: project outputs require commissioning')
        if verb == 'retires' and (edge['phase'] != 'commission' or edge['scope'] != 'site'):
            raise ValueError(f'{label}: retirement requires site commissioning')
        if verb == 'alternative':
            routes = [frozenset(route) for route in edge['routes']]
            if len(set(routes)) != len(routes):
                raise ValueError(f'{label}: repeated route')
            targets = set().union(*routes)
        else:
            targets = {edge['target']}
        for target in targets:
            if target not in kinds:
                raise ValueError(f'{label}: unknown target {target}')
            if target == start or kinds[target] not in destinations:
                raise ValueError(f'{label}: invalid target {target} ({kinds[target]})')
    return kinds


def reconcile(catalogue, ledger):
    """Index reviewed sources via the validated catalogue's existing provenance."""
    check_schema(ledger, 'reconciliation.schema.json')
    targets = {key: [] for key in source_ids()}
    for item in catalogue['definitions']:
        for source in item['sources']:
            targets[source].append(item['id'])

    reviewed = set()
    for row in ledger['decisions']:
        source, decision = row['source'], row['decision']
        if source not in targets:
            raise ValueError(f'Unknown review source: {source}')
        if source in reviewed:
            raise ValueError(f'Duplicate review: {source}')
        reviewed.add(source)
        count = len(targets[source])
        if decision == 'exclude':
            if count:
                raise ValueError(f'{source}: excluded source still has targets')
        elif not count:
            raise ValueError(f'{source}: no catalogue target for {decision}')
        elif decision == 'split' and count < 2:
            raise ValueError(f'{source}: split needs multiple targets')
        elif decision in {'retain', 'merge'} and count != 1:
            raise ValueError(f'{source}: {decision} needs exactly one target')

    # A citation from an unreviewed branch is not a completed merge.
    for row in ledger['decisions']:
        source = row['source']
        if row['decision'] == 'merge':
            target = targets[source][0]
            if not any(target in targets[other] for other in reviewed - {source}):
                raise ValueError(f'{source}: merge needs another reviewed source for {target}')
    return targets, targets.keys() - reviewed


def audit_reconciliation(targets, pending):
    """Check the completed 4C corpus without prohibiting partial editorial reviews."""
    if pending:
        raise ValueError(f'Unreviewed research sources: {sorted(pending)}')
    historical = {key for key in targets if key.startswith('smac:')}
    if len(historical) != 77 or len(targets) - len(historical) != 144:
        raise ValueError('Stage 4C expects 77 historical entries and 144 candidates')

    articles = {}
    for path in sorted((ROOT / 'retrospective').glob('*.md')):
        match = re.search(r'^\*\*Review: [^\n·]+ · ([A-Za-z0-9=]+) · ', read(path), re.MULTILINE)
        if not match:
            raise ValueError(f'Missing retrospective review ID: {path.name}')
        source = f'smac:{match.group(1)}'
        if source in articles:
            raise ValueError(f'Duplicate retrospective {source}: {articles[source]}, {path.name}')
        articles[source] = path.name
    if historical != articles.keys():
        raise ValueError(f'Retrospective IDs differ from smac.json: {sorted(historical ^ articles.keys())}')


def validate_school(school, kinds):
    check_schema(school, 'school.schema.json')

    def require_kind(key, allowed):
        if kinds.get(key) not in allowed:
            raise ValueError(f'School: unknown or incompatible definition {key}')

    require_kind('earth.backup', {'operation'})
    for key in school['region']['available']:
        require_kind(key, CONDITIONS)
    for key in school['region']['capacity']:
        require_kind(key, {'capability'})
    sites = {}
    for request in school['requests']:
        require_kind(request['project'], {'project'})
        if request['site'] in sites:
            raise ValueError(f"Duplicate request for {request['site']}")
        sites[request['site']] = request['project']
    base = school['commissioned']
    if base['site'] not in sites:
        raise ValueError('Commissioned site has no request')
    if sites[base['site']] != 'earth.install-pv':
        raise ValueError('School dispatch requires a rooftop PV request')
    for changes in [{}, *school['intervals'].values()]:
        state = base | changes
        for key in state['qualified']:
            require_kind(key, {'capability'})
        if not set(state['aggregate']) <= state['batteries'].keys():
            raise ValueError('Unknown battery in aggregation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', action='store_true', help='show decisions and their Earth IDs')
    parser.add_argument('--pending', action='store_true', help='list sources not yet reviewed')
    parser.add_argument('--audit', action='store_true', help='require complete Stage 4C coverage and matching retrospectives')
    args = parser.parse_args()
    try:
        data = load('catalogue.json')
        kinds = validate(data)
        validate_school(load('school.json'), kinds)
        ledger = load('reconciliation.json')
        targets, pending = reconcile(data, ledger)
        if args.audit:
            audit_reconciliation(targets, pending)
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Valid school fixture and catalogue: {len(kinds)} definitions, {len(data['relationships'])} relationships")
    for prefix in ('candidate:', 'smac:'):
        group = {key for key in targets if key.startswith(prefix)}
        print(f'{prefix} {len(group - pending)}/{len(group)} reviewed')
    if args.audit:
        counts = Counter(row['decision'] for row in ledger['decisions'])
        print('Stage 4C audit: complete, historical articles matched by ID')
        print(', '.join(f'{key}: {counts[key]}' for key in ('retain', 'split', 'merge', 'analogy', 'exclude')))
        print(f'Provenance links: {sum(map(len, targets.values()))}')
    if args.report:
        for row in ledger['decisions']:
            key = row['source']
            print(row['batch'], key, row['decision'], '->', ', '.join(targets[key]) or '(none)')
            print(' ', row['reason'])
    if args.pending:
        for key in sorted(pending):
            print(key, 'cited but pending' if targets[key] else 'pending')
