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

# AGENTS.md — PyDolphinScheduler (`apache-dolphinscheduler`)

PyDolphinScheduler is the official Python SDK for [Apache DolphinScheduler](https://dolphinscheduler.apache.org), enabling workflow-as-code definitions via Python APIs or YAML and submitting them directly to the DolphinScheduler REST API.

---

## Core Rules

1. **English-Only Output**: **All generated code, inline comments, docstrings, commit messages, and documentation must be written strictly in English.**
2. **REST API Architecture (No Py4J)**: The SDK communicates with DolphinScheduler exclusively over HTTP/REST via `httpx` (`pydolphinscheduler.client.DolphinClient`). Do not reintroduce `py4j`, `java_gateway`, or `ModelMeta`.
3. **API Dialect Compatibility**: Preserve compatibility with every DolphinScheduler release from `2.0.0` to `dev` through the `DS_3_1`, `DS_3_2`, and `DS_3_3` dialects in `pydolphinscheduler.client.dialect`. New API behavior differences belong in a dialect, not in scattered version checks.

---

## Tech Stack

- **Python**: `>= 3.10` (CI tests `3.10`–`3.15` across Linux, macOS, and Windows).
- **HTTP & Serialization**: `httpx>=0.28.0`, `ruamel.yaml>=0.18.0`, `stmdency>=0.0.5`.
- **CLI & Packaging**: `click>=8.1.0`, `uv_build`.
- **Storage / Resource Plugins (Optional Extras)**: `boto3>=1.40.0` (`s3`), `oss2>=2.19.0` (`oss`), `python-gitlab>=8.0.0` (`gitlab`).
- **Testing & Quality**: `pytest`, `pytest-cov`, `respx` (HTTP mocking), `freezegun`, `coverage` (minimum 90% required), `ruff`, `sphinx`, managed via `uv` and `pyproject.toml`.

---

## Repository Layout

```text
src/pydolphinscheduler/
├── client/            # HTTP transport (DolphinClient), auth (token / session), and v3/v4 ApiDialect
├── api/               # Domain REST API wrappers (WorkflowAPI, ProjectAPI, UserAPI, TenantAPI, DatasourceAPI, ResourceAPI, EnvironmentAPI)
├── core/              # Workflow, Task, TaskRelation, WorkflowContext, ParameterHelper, Engine, Resource, YAML workflow parser
├── models/            # Lightweight data models (Base, Project, User, Tenant, Datasource, Queue, WorkerGroup, Connection)
├── tasks/             # Built-in task plugins (Shell, Python, Sql, Spark, Flink, Http, Switch, Condition, SubWorkflow, Dependent, Kubernetes, HiveCli, etc.)
├── resources_plugin/  # Pluggable remote/local resource backends (Local, S3, OSS, GitHub, GitLab)
├── cli/               # Click CLI entrypoint (`pydolphinscheduler` -> `pydolphinscheduler.cli.commands:cli`)
├── utils/             # Date, file, string (`attr2camel`), version, and YAML parser utilities
├── examples/          # Runnable Python workflow examples
├── configuration.py   # Config loader (`PYDS_HOME/config.yaml` and `PYDS_*` env overrides over `default_config.yaml`)
├── constants.py       # Enums and constants (TaskType, Symbol, TaskFlag, TaskPriority, etc.)
└── exceptions.py      # Custom exception hierarchy (PyDSException, PyDSApiException, PyDSAuthException, etc.)

tests/
├── client/            # Unit tests for DolphinClient, ApiDialect, and api/ wrappers (mocked with respx)
├── core/              # Unit tests for Workflow, Task, parameters, resources, and YAML workflows
├── tasks/             # Unit tests for individual task plugins
├── resources_plugin/  # Unit tests for resource plugins
├── cli/               # CLI tests
├── integration/       # End-to-end tests against a running DolphinScheduler standalone server (Docker)
└── test_docs.py       # Verifies every task module has matching Sphinx docs and examples

docs/source/           # Sphinx documentation (`tasks/<task>.rst` must stay in sync with `src/pydolphinscheduler/tasks/`)
examples/yaml_define/  # YAML workflow examples
```

---

## Development & Test Commands

### Environment Setup

```shell
uv sync
```

### Linting & Formatting

Code style is enforced with `ruff` (line length `110`, target `py310`, Google-style docstrings configured in `pyproject.toml`):

```shell
# Auto-format and fix lint issues
uv run ruff format .
uv run ruff check --fix .

# Check only (CI mode)
uv run ruff format --check .
uv run ruff check .
```

### Unit Tests & Coverage

Unit tests exclude `tests/integration/` and `tests/testing/` (configured in `pyproject.toml`) and require `>= 90%` coverage:

```shell
uv run pytest --cov=pydolphinscheduler --cov-report term --cov-report xml:coverage.xml tests/

# Run a specific test file
uv run pytest tests/client/test_http.py
```

### Documentation Build

```shell
uv run sphinx-build -M clean docs/source docs/build && uv run sphinx-build -M html docs/source docs/build -W
```

### Integration Tests

Integration tests in `tests/integration/` require a DolphinScheduler standalone server (via Docker, or an already-running server when `skip_launch_docker=true` is set):

```shell
uv run pytest tests/integration/
# Against an already-running local server:
skip_launch_docker=true uv run pytest tests/integration/
```

In GitHub Pull Requests, integration tests are skipped by default unless `[run-it]` is included in the commit message.

---

## Coding & Contribution Conventions

1. **Apache-2.0 License Header**: Every new `.py` file must include the standard Apache License 2.0 header (checked by `apache/skywalking-eyes/header` in CI; see `.licenserc.yaml`).
2. **Type Annotations & Imports**: Use `from __future__ import annotations` in new modules; `ruff` enforces import sorting (`I`), `pyupgrade` (`UP`), and Google-style docstrings (`D`).
3. **Adding a New Task Type**:
   - Implement the task class in `src/pydolphinscheduler/tasks/<name>.py` inheriting from `Task` (or `Engine`).
   - Export it in `src/pydolphinscheduler/tasks/__init__.py` (`__all__`).
   - Add unit tests in `tests/tasks/test_<name>.py`.
   - Add Sphinx documentation in `docs/source/tasks/<name>.rst` with an `Example` section and `.. automodule:: pydolphinscheduler.tasks.<name>` directive (`tests/test_docs.py` will fail otherwise).
4. **Testing HTTP Calls**: Use `respx` to mock `httpx` requests in unit tests under `tests/client/` rather than hitting live servers.
5. **Markdown Links**: CI runs `markdown-link-check` on all `*.md` files (`.dlc.json`). Ensure any links added to Markdown files are valid.
