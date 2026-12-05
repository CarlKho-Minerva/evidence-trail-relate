"""Local repeatability measurements; no network, private data or subprocesses."""
import json
from pathlib import Path
import statistics
import time
import relate
import app

base = Path(__file__).parent
# A clean source checkout has no packaged wheel; runtime measurement must not depend on one.
(base / 'artifacts').mkdir(exist_ok=True)
fixture = json.loads((base / 'synthetic.json').read_text())
# Also measure a bounded chain at the depth limit, using wholly synthetic data.
chain = {'tasks': [{'id': str(i), 'title': 'Synthetic task ' + str(i), 'evidence': []} for i in range(21)],
         'dependencies': [[str(i), str(i+1)] for i in range(20)]}
results = {}
for name, data, root in [('demo', fixture, 'release'), ('depth_limit', chain, '0')]:
    elapsed = []
    for _ in range(100):
        start = time.perf_counter()
        with relate.connect(':memory:') as conn:
            app.load_graph(conn, data)
            report = app.inspect(conn, root)
        elapsed.append((time.perf_counter() - start) * 1000)
    results[name] = {'runs': 100, 'tasks': len(data['tasks']), 'edges': len(data['dependencies']),
                     'median_ms': statistics.median(elapsed), 'p95_ms': sorted(elapsed)[94], 'max_ms': max(elapsed)}
(base / 'artifacts/benchmark.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results, indent=2))
