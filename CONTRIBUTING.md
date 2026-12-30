<!--
Licensed to the Apache Software Foundation (ASF) under one
or more contributor license agreements.  See the NOTICE file
distributed with this work for additional information
regarding copyright ownership.  The ASF licenses this file
to you under the Apache License, Version 2.0 (the
"License"); you may not use this file except in compliance
with the License.  You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
KIND, either express or implied.  See the License for the
specific language governing permissions and limitations
under the License.
-->

# Contributing

Thank you for your interest in contributing to **PyDolphinScheduler** (`apache-dolphinscheduler`), the official Python SDK for Apache DolphinScheduler.

## Architecture Overview

PyDolphinScheduler lets you define workflows in Python or YAML and submit them directly to Apache DolphinScheduler's REST API over HTTP/HTTPS via `httpx` (`pydolphinscheduler.client.DolphinClient`).

- **`pydolphinscheduler.client`**: Unified HTTP transport (`DolphinClient`), token/session authentication, and `ApiDialect` for transparent compatibility across DolphinScheduler `v3` (3.2/3.3 `process-definition`) and `v4` (3.4+/dev `workflow-definition`) endpoints.
- **`pydolphinscheduler.api`**: Typed domain REST API wrappers (`WorkflowAPI`, `ProjectAPI`, `ResourceAPI`, `DatasourceAPI`, `EnvironmentAPI`, `TenantAPI`, `UserAPI`).
- **`pydolphinscheduler.core`**: Core workflow, task, dependency, parameter, and YAML parser abstractions.
- **`pydolphinscheduler.tasks`**: Built-in task plugins and the `@task` decorator.

For more details, see the [Architecture](./docs/source/architecture.rst) and [Core Concepts](https://dolphinscheduler.apache.org/python/concept.html) documentation.

## Development Environment Setup

Clone the repository and sync all dependencies (including test, lint, and documentation groups) using [uv](https://docs.astral.sh/uv/):

```shell
git clone git@github.com:apache/dolphinscheduler-sdk-python.git
cd dolphinscheduler-sdk-python
uv sync
```

We recommend opening the project in [PyCharm][pycharm] or VS Code rather than [IntelliJ IDEA][idea].

## Pull Request CI Triggers

We use [GitHub Actions][github-actions] to run CI checks on every pull request. To keep feedback fast on Apache Software Foundation (ASF) shared runners, PRs run a streamlined workflow by default (1 `checks` job + 1 `ubuntu-latest` `pytest` job covering Python `3.10` and `3.15`). You can opt into additional CI jobs with PR title markers:

* `[full-ci]`: Add `[full-ci]` to your **pull request title** to run the full `pytest` matrix across all supported Python versions (`3.10`–`3.15`) and operating systems (`ubuntu-latest`, `macOS-latest`, `windows-latest`). (`push` to `main` and daily `schedule` builds always run the full matrix.)
* `[run-it]`: Integration tests are skipped on pull requests by default. Add `[run-it]` to your **pull request title** or **latest Git commit message** (for `main` pushes) to run `integrate-test` against `apache/dolphinscheduler`.
* **Run everything**: Include both markers in your pull request title (e.g., `feat: ... [full-ci][run-it]`).

## Running Checks Locally

### All-in-One Check (Lint, Unit Tests, Docs)

```shell
uv run ruff format --check .
uv run ruff check .
uv run pytest --cov=pydolphinscheduler --cov-report term --cov-report xml:coverage.xml tests/
uv run sphinx-build -M clean docs/source docs/build && uv run sphinx-build -M html docs/source docs/build -W
```

> **Tip**: Run `uv sync --reinstall` if you update dependencies in `pyproject.toml` or encounter environment issues.

### Code Style (Ruff & pre-commit)

We use [Ruff][ruff] for linting, import sorting, and formatting (configured in `pyproject.toml`):

```shell
# Auto-format and fix lint issues
uv run ruff format .
uv run ruff check --fix .
```

You can also install [pre-commit](https://pre-commit.com/) so checks run automatically before each commit:

```shell
python -m pip install pre-commit
pre-commit install
```

### Building Documentation

We use [Sphinx][sphinx] with `-W` (warnings treated as errors) to build the documentation:

```shell
uv run sphinx-build -M clean docs/source docs/build && uv run sphinx-build -M html docs/source docs/build -W
```

If you prefer syncing only the documentation dependency group:

```shell
uv sync --group doc
uv run sphinx-build -M clean docs/source docs/build
uv run sphinx-build -M html docs/source docs/build -W
```

### Unit Tests & Coverage

Unit tests run with [pytest][pytest] and require at least **90% test [coverage][coverage]**:

```shell
uv run pytest --cov=pydolphinscheduler --cov-report term tests/
```

### Integration Tests

Integration tests in `tests/integration/` require a running DolphinScheduler standalone server (via [Docker](https://docs.docker.com/get-docker/) or a local server started from `apache/dolphinscheduler`).

#### Option 1: Launch Docker Container Automatically

```shell
# Clone apache/dolphinscheduler and build the standalone-server image
git clone git@github.com:apache/dolphinscheduler.git
cd dolphinscheduler
./mvnw -B clean install \
    -Dmaven.test.skip \
    -Dmaven.javadoc.skip \
    -Dmaven.checkstyle.skip \
    -Pdocker,release -Ddocker.tag=ci \
    -pl dolphinscheduler-standalone-server -am

# Return to dolphinscheduler-sdk-python and run integration tests
cd ../dolphinscheduler-sdk-python
uv run pytest tests/integration/
```

#### Option 2: Connect to an Already-Running Standalone Server

Start DolphinScheduler's `StandaloneServer` in IntelliJ IDEA (see the [DolphinScheduler development setup](https://dolphinscheduler.apache.org/#/en-us/docs/3.2.2/contribute/development-environment-setup)), then run:

```shell
skip_launch_docker=true uv run pytest tests/integration/
```

## License Headers & Third-Party Licenses

- Every new Python, YAML, or RST file must include the standard Apache-2.0 license header (verified in CI by `apache/skywalking-eyes/header`).
- If you add a new third-party dependency, add its license file under `licenses/` and document it in `LICENSE`.

## Documenting Breaking Changes

Whenever you modify or remove a public class, method, configuration key, or interface, document the migration path in [UPDATING.md](./UPDATING.md).

## References

[pycharm]: https://www.jetbrains.com/pycharm
[idea]: https://www.jetbrains.com/idea/
[github-actions]: https://github.com/features/actions
[pytest]: https://docs.pytest.org/en/latest/
[ruff]: https://docs.astral.sh/ruff/
[coverage]: https://coverage.readthedocs.io/en/latest/
[sphinx]: https://www.sphinx-doc.org/en/master/
