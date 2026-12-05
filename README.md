# Evidence Trail

Which tasks lack evidence statements, and which dependent tasks do those gaps affect? Evidence Trail answers that question with Relate's actual embedded database. It stores synthetic tasks and statements, uses parameterized Cypher to identify the target's direct and indirect dependencies, and traces the effects of each gap.

We separate representation, dependency traversal and gap impact because each answers a different part of the question. Statements outside the target's dependencies are irrelevant. A missing statement inside those dependencies needs an explanation of which tasks depend on it.

Each task is a `Task` node with a unique identifier and title. Each submitted statement becomes an `Evidence` node linked from its task by `HAS_EVIDENCE`. A `DEPENDS_ON` link points from a task to a task it requires. A known task with no statement links is an evidence gap; an unknown target identifier is an error. This supplies the nodes and link directions used by traversal and gap counting.

The sections below cover installation, the demonstration, safety limits and verification, then development tools and licenses.

This is a new project started December 5, 2026 for the Relate by Neo4j hackathon. It is a small runnable command-line app with an optional HTML report, not a deployed verification agent. All examples are invented. An evidence statement's presence is not proof that a test passed or that the statement is true, current or sufficient.

## Install and run

Use Python 3.9 or newer on a platform with a supported Relate wheel. The current build was tested on macOS arm64 with Python 3.14. Other platforms have not been tested here.

```sh
git clone https://github.com/CarlKho-Minerva/evidence-trail-relate.git
cd evidence-trail-relate
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python app.py --html demo.html
python app.py --target api
python app.py --fixture synthetic-complete.json --html ready.html
python -m unittest -v
```

The package is `relate-db==1.5.0`, imported as `relate`. Do not install the unrelated package named `relate`. No account, credential, server, AI model or paid service is needed.

The default example is an invented rain-alert project. `release` depends on `ui` and `privacy`; `ui` depends on `api`; `api` depends on `sensor`; and `release` also depends directly on `api`. The report includes the target, `release`, and its unique dependencies: `ui`, `privacy`, `api` and `sensor`. The `sensor` and `privacy` tasks lack statements. The sensor gap affects itself, `api`, `ui` and `release`; the privacy gap affects itself and `release`. An unrelated task is excluded. The two routes from `release` to `api` must not double-count its statements.

This case distinguishes transitive traversal from a direct-only implementation: the latter would miss the sensor gap when examining release's immediate dependencies. The complete fixture is a separate explicitly synthetic example; it does not attest that a real release is safe.

## Demonstration

The repository's `docs/` page will show an 80-second silent video of recorded CLI results from the actual SDK. It is a demonstration recording, not an interactive hosted execution service. Setup instructions above run the real app locally.

## Safety and limits

The app constructs a fresh in-memory graph for each run. Input and output paths must resolve inside the project. Input files are capped at 100,000 bytes. A fixture may contain at most 100 tasks, 200 edges and 10 statements per task; each statement may contain at most 240 characters. Dependency depth counts edges and is limited to 20. The sum of traversal-path counts across all roots is limited to 10,000. Cycles, duplicate identifiers or edges, missing endpoints and malformed inputs fail explicitly. All task values are query parameters, and HTML text is escaped.

Our testable claim is narrow: the report includes exactly the target and its transitive dependencies, identifies tasks without statements and counts statements once regardless of how many paths reach a task. The transitive, unrelated-task and reconvergent-path assertions follow from those rules; they test statement presence, not statement truth.

Tests exercise the actual Relate engine, including unknown targets, injection resistance, HTML escaping, commit and rollback, malformed inputs and path bounds. The final public-copy run, including the out-of-scope reverse-dependency regression, is recorded in `verification/tests-v2.txt` with its environment and command in `verification/README.md`. An initial fresh-copy test failed because a temporary directory was absent; the test now creates it. `measure.py` measures local runs; it is not a scalability promise. The graph loader expects a fresh connection, not an existing production graph.

Exit 0 means a report was produced, including a report with missing evidence. Runtime or input failures exit 2. The app cannot tell whether input statements are truly synthetic; never put private records, photographs, locations, credentials or real project attestations into it.

## Required development disclosure and licenses

An AI coding assistant in pi substantially authored the new code, synthetic fixtures, tests, report styling, documentation and demonstration. An automated development assistant checked the documentation against `app.py`, the synthetic fixtures and the successful local tests. It rewrote the opening to distinguish missing statements from missing checks, added the exact dependency example and clarified the input limits. This was automated editorial review, not a claim that Carl personally reviewed the writing. No earlier personal project was reused or relabeled. The running app calls no AI model. The product capabilities used are Relate's embedded Python SDK, parameterized Cypher traversal and aggregation, and transactions. Python standard-library modules format and validate data; Pillow and FFmpeg render the demonstration from actual recorded results.

Original project files are MIT licensed. Relate is Apache-2.0; its license is retained in `third_party/relate-LICENSE.txt`. This repository installs the published package rather than redistributing its binary wheel. See `SOURCES.md` for official SDK and program references. No private data or external media assets are included.

### Why this documentation is ordered this way

For judges and prospective users, the purpose and synthetic-data limitation come first, runnable commands second, then the demonstration, safeguards and provenance. This lets readers understand the result before trying it, while keeping its central limitation in view. Putting every safeguard before the commands would emphasize restrictions but delay the quick start; the dedicated safety heading makes those details easy to find again.
