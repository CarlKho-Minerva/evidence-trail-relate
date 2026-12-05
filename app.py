"""Evidence Trail: synthetic release readiness, powered by embedded Relate."""
import argparse
import html
import json
from pathlib import Path
import sys
import time
import relate

MAX_TASKS = 100
MAX_EDGES = 200
MAX_DEPTH = 20


def validate(data):
    if not isinstance(data, dict) or set(data) != {'tasks', 'dependencies'}:
        raise ValueError('Expected only tasks and dependencies')
    tasks, edges = data['tasks'], data['dependencies']
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= MAX_TASKS:
        raise ValueError('Expected 1..100 synthetic tasks')
    ids = set()
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'id', 'title', 'evidence'}:
            raise ValueError('Task needs id, title, evidence')
        if any(not isinstance(task[k], str) or not 1 <= len(task[k]) <= 120 for k in ('id', 'title')):
            raise ValueError('Task id/title must be nonempty strings of at most 120 characters')
        if task['id'] in ids:
            raise ValueError('Duplicate task id')
        ids.add(task['id'])
        if not isinstance(task['evidence'], list) or len(task['evidence']) > 10 or any(not isinstance(e, str) or not e.strip() or len(e) > 240 for e in task['evidence']):
            raise ValueError('Evidence must be up to 10 nonempty short synthetic statements')
    if not isinstance(edges, list) or len(edges) > MAX_EDGES:
        raise ValueError('Expected at most 200 dependencies')
    seen = set()
    adjacency = {i: [] for i in ids}
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2 or any(not isinstance(i, str) or i not in ids for i in edge):
            raise ValueError('Dependency endpoints must name existing tasks')
        pair = tuple(edge)
        if pair in seen:
            raise ValueError('Duplicate dependency')
        seen.add(pair)
        adjacency[edge[0]].append(edge[1])
    # Reject cycles and over-deep input before running a bounded Cypher traversal.
    active, depths = set(), {}
    def depth(node):
        if node in active:
            raise ValueError('Dependency cycle: readiness is undefined')
        if node in depths:
            return depths[node]
        active.add(node)
        value = max((1 + depth(child) for child in adjacency[node]), default=0)
        active.remove(node)
        if value > MAX_DEPTH:
            raise ValueError('Dependency depth exceeds 20')
        depths[node] = value
        return value
    for node in ids:
        depth(node)
    # Variable-length Cypher can enumerate reconvergent paths. Bound the total
    # path count across every root, not just node/edge counts, before querying.
    paths = {}
    def path_count(node):
        if node not in paths:
            paths[node] = 1 + sum(path_count(child) for child in adjacency[node])
        return paths[node]
    if sum(path_count(node) for node in ids) > 10_000:
        raise ValueError('Graph exceeds 10000 traversal paths; simplify dependencies')
    return data


def load_graph(conn, data):
    validate(data)
    conn.autocommit = False
    try:
        for task in data['tasks']:
            conn.execute('CREATE (:Task {id: $id, title: $title})', {'id': task['id'], 'title': task['title']})
            for evidence in task['evidence']:
                conn.execute('MATCH (t:Task {id: $id}) CREATE (t)-[:HAS_EVIDENCE]->(:Evidence {text: $text})', {'id': task['id'], 'text': evidence})
        for source, target in data['dependencies']:
            conn.execute('MATCH (a:Task {id: $source}), (b:Task {id: $target}) CREATE (a)-[:DEPENDS_ON]->(b)', {'source': source, 'target': target})
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.autocommit = True


def inspect(conn, root):
    if not list(conn.execute('MATCH (t:Task {id: $id}) RETURN t.id AS id', {'id': root})):
        raise ValueError('Unknown target task')
    # Deduplicate reachable nodes BEFORE evidence matching: reconvergent paths do
    # not multiply evidence counts. Relate, not Python, computes reachability.
    rows = list(conn.execute('''MATCH (:Task {id: $id})-[:DEPENDS_ON*0..20]->(t:Task)
        WITH DISTINCT t OPTIONAL MATCH (t)-[:HAS_EVIDENCE]->(e:Evidence)
        RETURN t.id AS id, t.title AS title, count(e) AS evidence_count
        ORDER BY t.id''', {'id': root}))
    gaps = [row['id'] for row in rows if row['evidence_count'] == 0]
    impact = []
    scope = [row['id'] for row in rows]
    for gap in gaps:
        affected = list(conn.execute('''MATCH (t:Task)-[:DEPENDS_ON*0..20]->(:Task {id: $id})
            WHERE t.id IN $scope
            RETURN DISTINCT t.id AS id ORDER BY t.id''', {'id': gap, 'scope': scope}))
        impact.append({'missing': gap, 'affected': [r['id'] for r in affected]})
    return {'target': root, 'ready': not gaps, 'reachable': rows, 'missing_evidence': gaps, 'impact': impact,
            'meaning': 'Ready means every reachable task has at least one evidence statement. Statements are not independently verified.'}


def render(report):
    esc = lambda x: html.escape(str(x), quote=True)
    rows = ''.join(f'<tr><td>{esc(r["id"])}</td><td>{esc(r["title"])}</td><td>{r["evidence_count"]}</td><td>{"Evidence present" if r["evidence_count"] else "MISSING"}</td></tr>' for r in report['reachable'])
    impact = ''.join(f'<li>Missing {esc(i["missing"])} affects {esc(", ".join(i["affected"]))}</li>' for i in report['impact'])
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Evidence Trail</title>
    <style>body{{font:18px system-ui;background:#101822;color:#e3edf4;max-width:900px;margin:40px auto;padding:24px}}table{{width:100%;border-collapse:collapse}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #536577}}h1{{color:#92e1cc}}small{{color:#b3c6d0}}</style>
    <h1>Evidence Trail</h1><p>Synthetic release target: <strong>{esc(report['target'])}</strong></p>
    <h2>{'Evidence complete' if report['ready'] else 'Not ready: evidence gaps'}</h2><p>{esc(report['meaning'])}</p>
    <table><caption>Dependency closure queried in embedded Relate</caption><thead><tr><th>Task</th><th>Work</th><th>Evidence</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table>
    <h2>What does each gap block?</h2><ul>{impact or '<li>No evidence gaps</li>'}</ul><small>Entirely synthetic data. No AI calls, accounts, remote database, or credentials.</small></html>'''


def main(argv=None):
    parser = argparse.ArgumentParser(description='Trace synthetic dependencies and missing evidence using real Relate. No private data permitted.')
    parser.add_argument('--fixture', type=Path, default=Path(__file__).parent / 'synthetic.json')
    parser.add_argument('--target', default='release')
    parser.add_argument('--html', type=Path, help='Optional standalone report path (must be inside this project)')
    args = parser.parse_args(argv)
    try:
        base = Path(__file__).resolve().parent
        if args.html and not args.html.resolve().is_relative_to(base):
            raise ValueError('Report output must be inside this project')
        if not args.fixture.resolve().is_relative_to(base):
            raise ValueError('Fixture must be inside this project; only synthetic data allowed')
        if args.fixture.stat().st_size > 100_000:
            raise ValueError('Fixture exceeds 100 KB')
        data = validate(json.loads(args.fixture.read_text()))
        start = time.perf_counter()
        with relate.connect(':memory:') as conn:
            load_graph(conn, data)
            report = inspect(conn, args.target)
        report['elapsed_ms'] = round((time.perf_counter() - start) * 1000, 3)
        print(json.dumps(report, indent=2))
        if args.html:
            args.html.write_text(render(report))
        return 0  # Evidence gaps are a valid report, not a runtime failure.
    except (ValueError, OSError, UnicodeError, RecursionError, relate.Error) as error:
        print(f'Evidence Trail error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
