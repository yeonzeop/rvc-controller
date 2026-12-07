#!/usr/bin/env python3
"""Check all 14 SD functions and exact direct calls in production C ASTs."""
import json
from pathlib import Path
from coverage import ROOT, FILES, run

EXPECTED = {
    'main': {'rvc_controller_cycle'},
    'rvc_controller_cycle': {'rvc_read_progress', 'rvc_read_sensors',
        'rvc_evaluate_situation', 'rvc_advance_fsm', 'rvc_split_plan', 'rvc_write_outputs'},
    'rvc_read_progress': {'rvc_platform_tick', 'rvc_motion_executed_degrees'},
    'rvc_read_sensors': {'rvc_acquire_snapshot', 'rvc_interpret_obstacle', 'rvc_interpret_dust'},
    'rvc_acquire_snapshot': {'rvc_platform_snapshot'},
    'rvc_interpret_obstacle': set(),
    'rvc_interpret_dust': set(),
    'rvc_evaluate_situation': set(),
    'rvc_advance_fsm': {'rvc_select_turn'},
    'rvc_select_turn': set(),
    'rvc_split_plan': set(),
    'rvc_write_outputs': {'rvc_send_direction', 'rvc_send_clean'},
    'rvc_send_direction': {'rvc_motion_start_turn', 'rvc_motion_maintain'},
    'rvc_send_clean': {'rvc_platform_clean'},
}


def descendants(node):
    yield node
    for child in node.get('inner', []):
        yield from descendants(child)


actual = {}
for path in FILES:
    ast = json.loads(run(['clang', '-std=c11', '-Iinclude', '-Isrc', '-Xclang',
                          '-ast-dump=json', '-fsyntax-only', path]))
    for function in ast['inner']:
        if function['kind'] != 'FunctionDecl':
            continue
        bodies = [n for n in function.get('inner', []) if n['kind'] == 'CompoundStmt']
        if not bodies:
            continue
        name = function['name']
        assert name not in actual, name
        calls = set()
        for node in descendants(bodies[0]):
            if node.get('kind') == 'CallExpr':
                references = [n['referencedDecl']['name'] for n in descendants(node['inner'][0])
                              if n.get('referencedDecl', {}).get('kind') == 'FunctionDecl']
                assert len(references) == 1, 'Unexpected indirect call'
                calls.add(references[0])
        actual[name] = calls
assert actual == EXPECTED, (actual, EXPECTED)
print(json.dumps({'modules': len(actual), 'passed': True,
                  'calls': {n: sorted(c) for n, c in actual.items()},
                  'scope': 'Exact direct-call sets; dynamic ordering is tested separately.'}, indent=2))
