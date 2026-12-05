# Official research and dependencies

Consulted December 5, 2026 during this new build. Public research tools only; no browser session, login, or account creation.

## Rules / overview

https://relate.devpost.com/
https://relate.devpost.com/rules

Direct public fetches returned HTTP 403 for both pages (also rules with a query suffix). The public research search provider returned extracted official-page passages, recorded below. This is not a claim that a direct browser/live fetch succeeded. Before submitting, recheck the official rules in your browser, particularly eligibility requirements and any updates. Research response IDs: mxagbbtu2kwkcc (overview), mxagbqfkuerdmt (rules), mxagerz9iqe1s7 (explicit AI clause).

Rules excerpts returned by the provider:

> The Contest runs from 6:00 PM PST on Wednesday, November 11, 2026 to 6:00 PM PST on Friday, December 11, 2026 (the "Contest Period"). Entries must be submitted, and must have been started, within the Contest Period.

> New projects only. The project must be started on or after Wednesday, November 11, 2026. Pre-existing projects will not be accepted. You may reuse your own earlier code or open-source libraries if you disclose them in your submission, and only work done during the Contest Period will be judged.

> AI-assisted development. You may use AI coding tools and models. You remain responsible for the result, including its originality and license compliance, and must describe any significant AI use in your submission.

> A link to the public GitHub repository described in Section 3, tagged with the topic relate.

> Setup instructions that let a judge install and run the project.

> A demo: a video of up to 2 minutes or a link to a working demo, plus screenshots if useful.

> A statement of which Product capabilities, third-party tools, and AI tools the project uses.

The returned rules header includes November 27 updates regarding judges supplying API keys for paid services. This project has no paid runtime services. The overview says Relate runs as a library with “no signup or server to deploy.” New-build-only rules were followed rather than the overview's broader suggestion about extending existing projects.

## Actual product documentation, directly fetched successfully

https://relatedb.ai/docs/get-started/install/

> pip install relate-db
> The package is `relate-db`; the import is `import relate`.

https://relatedb.ai/docs/get-started/python/

> `relate.connect()` returns a connection, and `execute()` runs one statement and returns a cursor over its rows.

> `:memory:` is a store that lives in the process and forgets everything when its connection closes.

> Every call is synchronous, and a connection belongs to the thread that opened it.

The documentation is marked verified against 1.5.0. Its examples show parameter dictionaries, `autocommit = False`, `commit()`, `rollback()`, `relate.ProgrammingError`, and context-managed connections. The app or its tests exercise each of these documented API features. A test discovered that `.single()` on zero rows raises ResultNotSingleError; the unknown-target check was corrected to inspect the rows rather than assume a null result.

https://github.com/relatedb/relate
https://raw.githubusercontent.com/relatedb/relate/main/LICENSE

The public raw LICENSE was fetched successfully and shows Apache License 2.0. The locally installed wheel's own LICENSE was separately copied into third_party; its metadata classifies Apache Software License. The installed version is asserted by the executable test suite. Runtime dependency declarations can also be inspected from the pinned published distribution; the binary wheel is not bundled here.

## Dependency inventory

- relate-db 1.5.0, official Python native bindings and embedded Rust engine; Apache-2.0. Source: https://github.com/relatedb/relate ; distribution: https://pypi.org/project/relate-db/1.5.0/ . The exact tested wheel digest is retained in verification/wheel-sha256.txt. No required external Python runtime dependencies without extras. This does not assert an audited inventory of every Rust crate compiled into the wheel; the submitter can obtain the release's native dependency notices/SBOM if needed.
- Python 3.14 local interpreter, Python Software Foundation license, pre-existing host tool. Application only uses standard-library modules plus Relate. Python interpreter was not redistributed.
- pip and venv: installation tooling, not application dependencies. Inventory is recorded by pip inspect; no browser/visualization/LLM framework installed.
- Original app, tests, measurements, synthetic datasets, CSS/HTML and documentation: newly created in this run, MIT license. No previous project code, external assets, or private data.

Evidence-use note: official SDK documentation supports the API descriptions; local tests check implementation behavior rather than trusting documentation alone. Synthetic fixtures illustrate dependency effects without exporting private project records, but they do not establish real-world release readiness. The executor subsequently read the issuer's native rules on December 5, 2026. They confirm the new-project, meaningful Relate use, public repository/topic, two-minute-or-shorter demo and significant AI-use disclosure requirements. Eligibility excludes government-agency employees and their immediate family and household members; that family/household fact remains unverified, so this publication is not a contest submission.

For provenance checks, rules come first because they define the submission requirements; SDK references explain the implementation, then licenses close the audit trail. An SDK-first order would help developers reach API references sooner but delay the eligibility warning.

No Relate logo or mascot is used or modified. No source repo was cloned, git initialized, remote created, or package installer script piped into a shell. A platform wheel was installed directly inside the state-local virtual environment.
