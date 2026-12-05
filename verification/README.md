# Local verification

The final public-source copy ran 12 real Relate 1.5.0 tests in 0.015 seconds: `tests-v2.txt`. The added regression proves that a missing statement does not pull an unrelated reverse-dependent task into the selected target's impact report. The installed package version is asserted in the suite.

This is a source-copy run using the existing state-local Relate environment, not a claim of testing every platform or a fresh installation on another machine. A fresh source checkout also ran `measure.py` successfully without a bundled wheel: 100 repetitions of each synthetic fixture, median 0.945 ms for the six-task example and 5.890 ms for the 21-task depth-limit chain. These are local descriptive timings, not production estimates.

History: the first fresh-copy test run failed because the temporary directory was absent. The test now creates it. `tests.txt` retains the earlier successful 11-test run before the added scope regression. Code review subsequently found and repaired the out-of-scope impact issue and the benchmark's missing-wheel dependency; final staged-code vet reported no issues.

The video was recorded before the scope regression fix. Its default fixtures and demonstrated outputs are unchanged by that fix. It is a recording, not an online database service. All fixtures are synthetic; statement presence is not proof of truth, safety or release readiness. Documentation review retained an advisory request for Carl's personal editorial review; no such human review is claimed.
