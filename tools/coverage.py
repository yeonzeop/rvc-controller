#!/usr/bin/env python3
"""AST statement accounting, GCC coverage, and executed masking-MC/DC pairs.

No dependency beyond Python, GCC/gcov, CMake, Clang (syntax inventory only).
Coverage fails closed for unsupported statement shapes or missing mappings.
"""
import argparse
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted((ROOT / 'src').glob('*.c'))


def run(args, *, cwd=ROOT, env=None):
    result = subprocess.run([str(a) for a in args], cwd=cwd, env=env,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'{args}: exit {result.returncode}\n{result.stdout}')
    return result.stdout


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def location(node, source):
    pos = node['range']['begin']
    pos = pos.get('expansionLoc', pos)
    assert 'offset' in pos, pos
    return source.count('\n', 0, pos['offset']) + 1


def inventory(file, clang):
    source = file.read_text()
    ast = json.loads(run([clang, '-std=c11', '-Iinclude', '-Isrc', '-Xclang',
                          '-ast-dump=json', '-fsyntax-only', file]))
    statements = []
    decisions = []

    def decision(line, expression):
        # Current production predicates are single atoms, AND-only, or OR-only.
        # Reject more complex syntax instead of claiming unsupported masking proof.
        assert not ('&&' in expression and '||' in expression), expression
        terms = re.split(r'\s*(?:&&|\|\|)\s*', expression)
        decisions.append(dict(file=str(file.relative_to(ROOT)), line=line,
                              expression=expression, terms=terms,
                              operator='and' if '&&' in expression else
                                       'or' if '||' in expression else 'single'))

    def walk(node):
        kind = node['kind']
        children = node.get('inner', [])
        if kind == 'CompoundStmt':
            for child in children:
                walk(child)
            return
        if kind == 'ForStmt':
            # for (;;) has no executable initializer, condition or increment.
            assert all(not c for c in children[:-1]), children
            walk(children[-1])
            return
        line = location(node, source)
        text = source.splitlines()[line - 1].strip()
        if kind == 'DeclStmt':
            initialized = [c for c in children if c.get('init')]
            if not initialized:
                return
            assert len(children) == len(initialized) == 1
            if '_Bool' in initialized[0]['type']['qualType']:
                expression = text.split('=', 1)[1].rstrip(';').strip()
                if any(op in expression for op in ['&&', '||', '==', '!=', '<', '>']):
                    decision(line, expression)
        elif kind == 'IfStmt':
            assert text.startswith('if (') and text.endswith(') {'), text
            decision(line, text[4:-3])
            for child in children[1:]:
                walk(child)
        elif kind not in {'ReturnStmt', 'CallExpr', 'BinaryOperator'}:
            raise ValueError(f'Unsupported executable statement {kind}: {file}:{line}')
        statements.append(dict(file=str(file.relative_to(ROOT)), line=line,
                               kind=kind, source=text))

    for node in ast['inner']:
        if node['kind'] == 'FunctionDecl':
            bodies = [c for c in node.get('inner', []) if c['kind'] == 'CompoundStmt']
            for body in bodies:
                walk(body)
    assert len({s['line'] for s in statements}) == len(statements)
    return sorted(statements, key=lambda s: s['line']), decisions


def collect_gcov(build, out, gcov):
    native = {}
    logs = []
    for file in FILES:
        target = 'rvc_entry_test' if file.name == 'main.c' else 'rvc'
        matches = list((build / 'CMakeFiles' / f'{target}.dir').rglob(file.name + '.gcno'))
        assert len(matches) == 1, matches
        logs.append(run([gcov, '-j', '-b', '-c', '-g', matches[0]], cwd=out))
        raw = json.loads(gzip.open(out / (file.name + '.gcov.json.gz')).read())
        write_json(out / (file.name + '.gcov.json'), raw)
        entries = [f for f in raw['files'] if Path(f['file']).resolve() == file]
        assert len(entries) == 1
        native[str(file.relative_to(ROOT))] = entries[0]
    (out / 'gcov.log').write_text('\n'.join(logs))
    return native


TRACE_HEADER = '''#include <stdbool.h>
bool rvc_cov_term(unsigned index, bool value);
bool rvc_cov_decision(unsigned id, bool value);
'''
TRACE_RUNTIME = r'''#include "decision_trace.h"
#include <stdio.h>
#include <stdlib.h>
static int values[16] = {-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1,-1};
static unsigned sequence;
bool rvc_cov_term(unsigned index, bool value)
{
    values[index] = value;
    return value;
}
bool rvc_cov_decision(unsigned id, bool value)
{
    const char *path = getenv("RVC_TRACE_FILE");
    if (path) {
        FILE *stream = fopen(path, "a");
        if (!stream) abort();
        fprintf(stream, "{\"test\":\"%s\",\"sequence\":%u,\"decision\":%u,\"result\":%d,\"terms\":[",
                getenv("RVC_TRACE_TEST"), sequence++, id, value);
        for (unsigned i = 0; i < 16; ++i) fprintf(stream, "%s%d", i ? "," : "", values[i]);
        fprintf(stream, "]}\n");
        fclose(stream);
    }
    for (unsigned i = 0; i < 16; ++i) values[i] = -1;
    return value;
}
'''


def independence_pair(rows, term):
    """Find opposite outcomes with this atom toggled and others equal/masked.

    Only pure conjunctions/disjunctions or one-atom decisions are supported.
    Both observations must evaluate the atom of interest (no inferred values).
    """
    for a, b in itertools.combinations(rows, 2):
        if a['result'] == b['result']:
            continue
        if {a['terms'][term], b['terms'][term]} != {0, 1}:
            continue
        if any(a['terms'][i] != b['terms'][i] and
               a['terms'][i] != -1 and b['terms'][i] != -1
               for i in range(len(a['terms'])) if i != term):
            continue
        return [a, b]
    return None


def trace_pairs(args, decisions, out):
    source_root = args.build / 'trace-source'
    source_root.mkdir(exist_ok=True)
    for file in FILES:
        lines = file.read_text().splitlines()
        for d in decisions:
            if d['file'] != str(file.relative_to(ROOT)):
                continue
            operator = {'and': ' && ', 'or': ' || ', 'single': ''}[d['operator']]
            terms = [f'rvc_cov_term({i}, ({term}))' for i, term in enumerate(d['terms'])]
            replacement = f'rvc_cov_decision({d["id"]}, ({operator.join(terms)}))'
            line = lines[d['line'] - 1]
            assert line.count(d['expression']) == 1
            lines[d['line'] - 1] = line.replace(d['expression'], replacement)
        (source_root / file.name).write_text('#include "decision_trace.h"\n' + '\n'.join(lines) + '\n')
    (source_root / 'decision_trace.h').write_text(TRACE_HEADER)
    runtime = source_root / 'decision_trace.c'
    runtime.write_text(TRACE_RUNTIME)
    trace_build = args.build / 'trace-build'
    cache = (args.build / 'CMakeCache.txt').read_text()

    def cached(key):
        return re.search(r'^' + key + r':[^=]*=(.*)$', cache, re.M)[1]

    configure = run(['cmake', '-S', ROOT, '-B', trace_build,
                     '-DCMAKE_C_COMPILER=' + cached('CMAKE_C_COMPILER'),
                     '-DCMAKE_CXX_COMPILER=' + cached('CMAKE_CXX_COMPILER'),
                     '-DRVC_GTEST_ROOT=' + cached('RVC_GTEST_ROOT'),
                     '-DRVC_SOURCE_ROOT=' + str(source_root),
                     '-DRVC_TRACE_RUNTIME=' + str(runtime), '-DRVC_COVERAGE=OFF'])
    (out / 'trace-configure.log').write_text(configure)
    (out / 'trace-build.log').write_text(run(['cmake', '--build', trace_build, '-j', '4']))
    catalog = json.loads(run(['ctest', '--test-dir', trace_build, '--show-only=json-v1']))
    raw_path = out / 'decision-trace.jsonl'
    raw_path.write_text('')
    test_log = []
    for test in catalog['tests']:
        env = dict(os.environ, RVC_TRACE_FILE=str(raw_path), RVC_TRACE_TEST=test['name'])
        test_log.append(run(test['command'], env=env))
    (out / 'trace-tests.log').write_text('\n'.join(test_log))
    traces = [json.loads(s) for s in raw_path.read_text().splitlines()]
    pairs = []
    for d in decisions:
        n = len(d['terms'])
        rows = [r for r in traces if r['decision'] == d['id']]
        for r in rows:
            r['terms'] = r['terms'][:n]
            # Confirm a raw observed short-circuit evaluation has the correct result.
            if d['operator'] == 'and':
                assert r['result'] == int(all(t == 1 for t in r['terms']))
            elif d['operator'] == 'or':
                assert r['result'] == int(any(t == 1 for t in r['terms']))
            else:
                assert r['result'] == r['terms'][0]
        for term in range(n):
            found = independence_pair(rows, term)
            pairs.append(dict(decision=d, condition_index=term,
                              condition=d['terms'][term], pair=found))
    return pairs, len(catalog['tests'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', type=Path, default=ROOT / 'build')
    parser.add_argument('--gcov', default='gcov-16')
    parser.add_argument('--clang', default='clang')
    args = parser.parse_args()
    args.build = args.build.resolve()
    out = ROOT / 'artifacts/Implementation/coverage'
    out.mkdir(exist_ok=True)
    statements, decisions = [], []
    for file in FILES:
        s, d = inventory(file, args.clang)
        statements.extend(s)
        decisions.extend(d)
    for i, d in enumerate(decisions):
        d['id'] = i
    # Delete only coverage counters in this build; preserve all source and tests.
    for path in (args.build / 'CMakeFiles').rglob('*.gcda'):
        path.unlink()
    log = run(['ctest', '--test-dir', args.build, '--output-on-failure'])
    (out / 'tests.log').write_text(log)
    native = collect_gcov(args.build, out, args.gcov)
    branches = []
    gcc_conditions = []
    for file, entry in native.items():
        lines = {l['line_number']: l for l in entry['lines']}
        for s in [s for s in statements if s['file'] == file]:
            assert s['line'] in lines, f'Missing GCC statement mapping: {s}'
            s['execution_count'] = lines[s['line']]['count']
        for line in entry['lines']:
            for index, b in enumerate(line['branches']):
                branches.append(dict(file=file, line=line['line_number'], index=index, **b))
            for condition in line['conditions']:
                gcc_conditions.append(dict(file=file, line=line['line_number'], **condition))
    pairs, traced_tests = trace_pairs(args, decisions, out)
    write_json(out / 'statements.json', statements)
    write_json(out / 'branches.json', branches)
    write_json(out / 'gcc-conditions.json', gcc_conditions)
    write_json(out / 'mcdc-pairs.json', pairs)
    rows = ['# MC/DC independence pairs', '',
            'Masking MC/DC. `-` means short-circuited. Each observation is identified '
            'by CTest name and per-process sequence number.', '',
            '| Source / decision | Condition | Evaluation A | Evaluation B |',
            '|---|---|---|---|']
    def observation(r):
        values = ','.join('-' if v < 0 else str(v) for v in r['terms'])
        return f"`{r['test']}#{r['sequence']}`: {values} → {r['result']}"
    for pair in pairs:
        d = pair['decision']
        a, b = (map(observation, pair['pair']) if pair['pair'] else ('uncovered', 'uncovered'))
        row = (f"| `{d['file']}:{d['line']}` `{d['expression']}` | "
               f"`{pair['condition']}` | {a} | {b} |")
        rows.append(row.replace('||', '&#124;&#124;'))
    (out / 'mcdc_pairs.md').write_text('\n'.join(rows) + '\n')
    metrics = {}
    for name, covered, total in [
        ('Statement', sum(s['execution_count'] > 0 for s in statements), len(statements)),
        ('Branch', sum(b['count'] > 0 for b in branches), len(branches)),
        ('MC/DC', sum(p['pair'] is not None for p in pairs), len(pairs)),
    ]:
        metrics[name] = dict(covered=covered, total=total,
                             percent=100 * covered / total if total else None)
    assert all(m['total'] for m in metrics.values()), 'Zero obligations require explicit review'
    summary = dict(metrics=metrics, traced_tests=traced_tests,
                   native_gcc_condition_outcomes=dict(
                       covered=sum(c['covered'] for c in gcc_conditions),
                       total=sum(c['count'] for c in gcc_conditions)),
                   source_sha256={str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
                                  for f in FILES},
                   gcov_version=run([args.gcov, '--version']).splitlines()[0],
                   clang_version=run([args.clang, '--version']).splitlines()[0])
    write_json(out / 'summary.json', summary)
    print(json.dumps(summary, indent=2))
    assert all(m['percent'] >= 90 for m in metrics.values()), 'Coverage gate failed'
    assert all(c['covered'] == c['count'] for c in gcc_conditions), 'Native MC/DC has gaps'


if __name__ == '__main__':
    main()
