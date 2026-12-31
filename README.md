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

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/source/_static/logo_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./docs/source/_static/logo_light.svg">
    <img alt="PyDolphinScheduler" src="./docs/source/_static/logo_light.svg" width="260">
  </picture>
</p>

[![PyPi Version](https://img.shields.io/pypi/v/apache-dolphinscheduler.svg?style=flat-square&logo=PyPi)](https://pypi.org/project/apache-dolphinscheduler/)
[![PyPi Python Versions](https://img.shields.io/pypi/pyversions/apache-dolphinscheduler.svg?style=flat-square&logo=python)](https://pypi.org/project/apache-dolphinscheduler/)
[![PyPi License](https://img.shields.io/:license-Apache%202-blue.svg?style=flat-square)](https://raw.githubusercontent.com/apache/dolphinscheduler-sdk-python/main/LICENSE)
[![PyPi Status](https://img.shields.io/pypi/status/apache-dolphinscheduler.svg?style=flat-square)](https://pypi.org/project/apache-dolphinscheduler/)
[![Downloads](https://static.pepy.tech/badge/apache-dolphinscheduler/month)](https://pepy.tech/project/apache-dolphinscheduler)
![Coverage Status](https://img.shields.io/codecov/c/github/apache/dolphinscheduler-sdk-python/main.svg?style=flat-square)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![CI](https://github.com/apache/dolphinscheduler-sdk-python/actions/workflows/ci.yaml/badge.svg)](https://github.com/apache/dolphinscheduler-sdk-python/actions/workflows/ci.yaml)
[![Twitter Follow](https://img.shields.io/twitter/follow/dolphinschedule.svg?style=social&label=Follow)](https://twitter.com/dolphinschedule)

**PyDolphinScheduler** is the official Python SDK for [Apache DolphinScheduler](https://dolphinscheduler.apache.org). It lets you define, schedule, and trigger workflows using Python code or declarative YAML (*workflow-as-code*), communicating directly with DolphinScheduler over its REST API.

> [!IMPORTANT]
> **Starting with PyDolphinScheduler 5.0.0, workflows are submitted through the DolphinScheduler REST API.**
>
> - One release supports **every DolphinScheduler version from 2.0.0 onward** (up to `3.4.x` / `dev`). You do not need to match SDK and server versions.
> - The SDK detects your server automatically and picks the right `ApiDialect`. Pin it with `api.dialect` only if you want to skip the one-time probe.
> - Nothing extra is needed on the server: if the API server is reachable, you can submit.

![One SDK for every DolphinScheduler version](./docs/source/_static/unified-rest-support.svg)

## Highlights

- **Pythonic DAG API & `@task` Decorator**: Define workflows with context managers and `>>` / `<<` operators, or wrap plain Python functions with `@task`.
- **Declarative YAML Workflows**: Author workflows in YAML with built-in macros (`$FILE`, `$WORKFLOW`, `$ENV`, `${CONFIG.*}`) and deploy via the CLI.
- **One SDK for Every Server Version**: Talks to the DolphinScheduler REST API over HTTP (`httpx`) and automatically adapts to any server from `2.0.0` through `3.4.x` / `dev`.
- **21+ Built-in Task Types**: Shell, Python, SQL, Hive CLI, Spark, Flink, MapReduce, Kubernetes, HTTP, DataX, MLflow, Switch, Condition, SubWorkflow, and more.
- **Pluggable Resource Backends**: Load scripts and SQL files from Local disk, GitHub, GitLab, Amazon S3, or Aliyun OSS.

## Hello World

```python
from pydolphinscheduler.core.workflow import Workflow
from pydolphinscheduler.tasks.shell import Shell

with Workflow(name="hello_world", schedule="0 0 0 * * ? *", start_time="2026-01-01") as workflow:
    extract = Shell(name="extract", command="echo 'Extracting data...'")
    transform = Shell(name="transform", command="echo 'Transforming data...'")
    extract >> transform
    workflow.run()
```

## Quick Start

### Prerequisites

- Python `>= 3.10` (tested on `3.10`–`3.15`)
- A running Apache DolphinScheduler server (`2.0.0` or later), or Docker for local development

### 1. Install

```shell
# Install core SDK
python -m pip install apache-dolphinscheduler

# Or with optional cloud resource plugin extras (s3, oss, gitlab, or all)
python -m pip install "apache-dolphinscheduler[all]"

# Verify installation
pydolphinscheduler version
```

### 2. Start DolphinScheduler (Local Docker)

```shell
docker run --name dolphinscheduler-standalone-server \
  -p 12345:12345 \
  -d apache/dolphinscheduler-standalone-server:latest
```

Once started, open the DolphinScheduler Web UI at `http://localhost:12345/dolphinscheduler`. For other installation methods, see the [DolphinScheduler Quick Start](https://dolphinscheduler.apache.org/#/en-us/docs/3.2.2/guide/start/quick-start).

### 3. Run an Example

Built-in runnable examples are bundled in the package ([`src/pydolphinscheduler/examples`](src/pydolphinscheduler/examples)). Run the `tutorial` example directly with the CLI:

```shell
pydolphinscheduler example run tutorial
```

You can also list all built-in examples, inspect an example's source code, or copy one locally to customize it:

```shell
pydolphinscheduler example list
pydolphinscheduler example show tutorial
pydolphinscheduler example copy tutorial
```

For production or remote servers, generate an Access Token in the DolphinScheduler Web UI (**Security -> Token manage**) and configure `PYDS_API_URL` and `PYDS_API_TOKEN`:

```shell
export PYDS_API_URL="http://<YOUR-API-SERVER-HOST>:12345/dolphinscheduler"
export PYDS_API_TOKEN="<YOUR-ACCESS-TOKEN>"
pydolphinscheduler example run tutorial
```

After running the example, open **Project -> Workflow -> Workflow Definition** in the Web UI to inspect the generated DAG and its execution under **Workflow Instance**.

## Documentation

Full documentation—including tutorials, architecture, task references, YAML workflows, and troubleshooting—is available at [dolphinscheduler.apache.org/python](https://dolphinscheduler.apache.org/python/index.html). Documentation is built from [`docs/source`](./docs/source); issues and pull requests are welcome. Upgrading from an older release? See [UPDATING.md](./UPDATING.md).

## Contributing

Check out [open issues on GitHub](https://github.com/apache/dolphinscheduler-sdk-python/issues) and read [CONTRIBUTING.md](./CONTRIBUTING.md) to set up your local development environment.

## Release

Maintainers can follow [RELEASE.md](./RELEASE.md) to prepare and publish a new release.
