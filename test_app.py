import copy
import json
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch
import relate
import app

FIXTURE = json.loads((Path(__file__).parent / 'synthetic.json').read_text())

class EvidenceTests(unittest.TestCase):
    def report(self, data, root='release'):
        with relate.connect(':memory:') as conn:
            app.load_graph(conn, data)
            return app.inspect(conn, root)

    def test_real_version(self):
        self.assertEqual(relate.__version__, '1.5.0')

    def test_impact_stays_within_target_scope(self):
        data = json.loads(json.dumps(FIXTURE))
        data['tasks'].append({'id': 'other-release', 'title': 'Separate synthetic release', 'evidence': ['Synthetic statement']})
        data['dependencies'].append(['other-release', 'sensor'])
        report = self.report(data)
        self.assertNotIn('other-release', [row['id'] for row in report['reachable']])
        sensor = next(item for item in report['impact'] if item['missing'] == 'sensor')
        self.assertNotIn('other-release', sensor['affected'])
        self.assertIn('release', sensor['affected'])

    def test_transitive_gaps_and_reconvergence(self):
        report = self.report(FIXTURE)
        self.assertEqual(report['missing_evidence'], ['privacy', 'sensor'])
        self.assertFalse(report['ready'])
        self.assertNotIn('unrelated', [r['id'] for r in report['reachable']])
        self.assertEqual(next(r for r in report['reachable'] if r['id'] == 'api')['evidence_count'], 1)
        self.assertEqual(report['impact'][1]['affected'], ['api', 'release', 'sensor', 'ui'])

    def test_repair_with_real_transaction(self):
        with relate.connect(':memory:') as conn:
            app.load_graph(conn, FIXTURE)
            conn.autocommit = False
            conn.execute("MATCH (t:Task) WHERE t.id IN ['sensor', 'privacy'] CREATE (t)-[:HAS_EVIDENCE]->(:Evidence {text: 'Synthetic test passed'})")
            self.assertTrue(app.inspect(conn, 'release')['ready'])
            conn.rollback()
            self.assertFalse(app.inspect(conn, 'release')['ready'])
            conn.autocommit = True
            conn.execute("MATCH (t:Task) WHERE t.id IN ['sensor', 'privacy'] CREATE (t)-[:HAS_EVIDENCE]->(:Evidence {text: 'Synthetic test passed'})")
            self.assertTrue(app.inspect(conn, 'release')['ready'])

    def test_unknown_target(self):
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            self.report(FIXTURE, 'absent')

    def test_no_query_injection(self):
        data = {'tasks': [{'id': "x' MATCH (n) DETACH DELETE n //", 'title': '<script>alert(1)</script>', 'evidence': []}], 'dependencies': []}
        report = self.report(data, data['tasks'][0]['id'])
        self.assertEqual(len(report['reachable']), 1)
        rendered = app.render(report)
        self.assertNotIn('<script>', rendered)
        self.assertIn('&lt;script&gt;', rendered)

    def test_invalid_input(self):
        cases = [None, {}, {'tasks': [], 'dependencies': []}]
        for mutation in ('duplicate', 'dangling', 'cycle', 'bad_evidence', 'duplicate_edge'):
            data = copy.deepcopy(FIXTURE)
            if mutation == 'duplicate': data['tasks'].append(data['tasks'][0])
            if mutation == 'dangling': data['dependencies'].append(['release', 'absent'])
            if mutation == 'cycle': data['dependencies'].append(['sensor', 'release'])
            if mutation == 'bad_evidence': data['tasks'][0]['evidence'] = [' ']
            if mutation == 'duplicate_edge': data['dependencies'].append(data['dependencies'][0])
            cases.append(data)
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError): app.validate(case)

    def test_depth_and_path_budgets(self):
        tasks = [{'id': str(i), 'title': str(i), 'evidence': []} for i in range(22)]
        with self.assertRaisesRegex(ValueError, 'depth'):
            app.validate({'tasks': tasks, 'dependencies': [[str(i), str(i+1)] for i in range(21)]})
        tasks = tasks[:16]
        with self.assertRaisesRegex(ValueError, 'paths'):
            app.validate({'tasks': tasks, 'dependencies': [[str(i), str(j)] for i in range(16) for j in range(i+1, 16)]})

    def test_sdk_error_and_recovery(self):
        with relate.connect(':memory:') as conn:
            with self.assertRaises(relate.ProgrammingError):
                conn.execute('RETURN $missing AS value')
            self.assertEqual(conn.execute('RETURN 1 AS ok').single()['ok'], 1)

    def test_loader_rolls_back_on_sdk_failure(self):
        with relate.connect(':memory:') as conn:
            conn.execute('CREATE (:Task {id: "existing", title: "existing"})')
            # A proxy injects a genuine SDK syntax failure after one successful write.
            class Fault:
                def __init__(self): self.calls = 0
                @property
                def autocommit(self): return conn.autocommit
                @autocommit.setter
                def autocommit(self, value): conn.autocommit = value
                def execute(self, query, params):
                    self.calls += 1
                    return conn.execute('NOT CYPHER' if self.calls == 2 else query, params)
                def commit(self): conn.commit()
                def rollback(self): conn.rollback()
            with self.assertRaises(relate.Error): app.load_graph(Fault(), FIXTURE)
            self.assertEqual(conn.execute('MATCH (t:Task) RETURN count(t) AS n').single()['n'], 1)
            self.assertTrue(conn.autocommit)

    def test_malformed_files(self):
        base = Path(__file__).parent
        (base / 'tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=base / 'tmp') as directory:
            path = Path(directory) / 'synthetic-bad.json'
            for payload in (b'{bad json', b'\xff', b'[' * 2000 + b']' * 2000, b' ' * 100_001):
                path.write_bytes(payload)
                with self.subTest(payload_length=len(payload)), patch('sys.stderr'):
                    self.assertEqual(app.main(['--fixture', str(path)]), 2)

    def test_cli_boundary_and_failure(self):
        with patch('sys.stderr'):
            self.assertEqual(app.main(['--fixture', '/etc/passwd']), 2)
            self.assertEqual(app.main(['--html', '/tmp/not-allowed.html']), 2)
            self.assertEqual(app.main(['--target', 'unknown']), 2)

if __name__ == '__main__': unittest.main()
