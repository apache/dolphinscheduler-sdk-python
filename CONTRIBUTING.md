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

pydolphinscheduler is python API for Apache DolphinScheduler, it just defines what workflow look like instead of
store or execute it. We here use [py4j][py4j] to dynamically access Java Virtual Machine.

## Setup Develop Environment

**PyDolphinScheduler** use GitHub to hold all source code, you should clone the code before you do same change.

```shell
git clone git@github.com:apache/dolphinscheduler-sdk-python.git
```

Now, we should install all dependence to make sure we could run test or check code style locally

```shell
uv sync
```

Next, we have to open pydolphinscheduler project in you editor. We recommend you use [pycharm][pycharm]
instead of [IntelliJ IDEA][idea] to open it.

## Brief Concept

Apache DolphinScheduler is design to define workflow by UI, and pydolphinscheduler try to define it by code. When
define by code, user usually do not care user, tenant, or queue exists or not. All user care about is created
a new workflow according the code definition. So we have some **models object** in `pydolphinscheduler/models`
directory, their only check object exists or not, and create them if not exists.

More detail about core concept, please read [concept](https://dolphinscheduler.apache.org/python/concept.html)
in our documentation.

## Syntax To Trigger Specific CI During Pull Request

We use [GitHub Actions][github-actions] to run CI automatically when you push code to GitHub.
To keep PR feedback fast on Apache Software Foundation (ASF) shared runners—where `macOS-latest` / `windows-latest`
queues and multi-stage `needs:` chains previously caused runs to wait ~50 minutes—PRs run a streamlined workflow by
default (1 `checks` job + 1 `ubuntu-latest` `pytest` job testing Python `3.10` and `3.13`). You can use the following
markers to trigger additional CI steps when needed:

* `[full-ci]`: Add `[full-ci]` to your **pull request title** to run the full `pytest` matrix across all supported
  Python versions (`3.10`–`3.14`) and operating systems (`ubuntu-latest`, `macOS-latest`, `windows-latest`).
  (`push` to `main` and daily `schedule` builds always run the full matrix automatically.)
* `[run-it]`: By default, integration tests are skipped in pull requests. Add `[run-it]` to your **pull request title**,
  **pull request description**, or **latest Git commit message** (for `main` pushes) to run `integrate-test`.
  This is useful when changing API client / server interaction logic against `apache/dolphinscheduler`.
* **Trigger all CI steps**: Include both `[full-ci]` and `[run-it]` in your pull request title (e.g., `feat: ... [full-ci][run-it]`).

## Test Your Code

Linting and tests is very important for open source project, so we pay more attention to it. We have continuous
integration service run by GitHub Action to test whether the patch is good or not, which you could jump to
section [With GitHub Action](#with-github-action) see more detail.

And to make more convenience to local tests, we also have the way to run your [test automated with uv](#automated-testing-with-uv)
locally(*run all tests except integrate test with need docker environment*). It is helpful when your try to find out the
detail when continuous integration in GitHub Action failed, or you have a great patch and want to test local first.

Besides [automated testing with uv](#automated-testing-with-uv) locally, we also have a [manual way](#manually)
run tests. And it is scattered commands to reproduce each step of the integration test we told about.

* Remote
  * [With GitHub Action](#with-github-action)
* Local
  * [Automated Testing With uv](#automated-testing-with-uv)(including all but integrate test)
  * [Manually](#manually)(with integrate test)

### With GitHub Action

GitHub Actions tests `pydolphinscheduler` across Python versions `3.10|3.11|3.12|3.13|3.14` and operating systems
`linux|macOS|windows`. On `pull_request` events, CI runs a fast-path subset (`checks` + `ubuntu-latest` Python `3.10`
and `3.13`) by default to avoid long ASF shared-runner queues; the full matrix runs automatically on `main` pushes,
daily `schedule` builds, or when `[full-ci]` is included in the PR title (see
[Syntax To Trigger Specific CI During Pull Request](#syntax-to-trigger-specific-ci-during-pull-request)).

### Automated Testing With uv

[uv](https://docs.astral.sh/uv/) is used to manage the Python virtual environment, dependencies (configured in `pyproject.toml` and `uv.lock`), and development tasks. Install `uv` and sync all development dependencies:

```shell
uv sync
```

Then you can run lint checks, unit tests, and documentation builds locally:

```shell
uv run ruff format --check .
uv run ruff check .
uv run pytest --cov=pydolphinscheduler --cov-report term --cov-report xml:coverage.xml tests/
uv run make -C docs clean && uv run make -C docs html
```

If you failed section `lint`, you could try to run auto-fix commands:

```shell
uv run ruff format .
uv run ruff check --fix .
```

> NOTE: You can run `uv sync --reinstall` if you change dependencies in `pyproject.toml` or encounter environment issues.

### Manually

* For code style lint, see [Code Style Using pre-commit](#code-style-using-pre-commit)
* For unit test, see [Unit Test Manually](#unit-test-manually)
* For document build, see [Build Document Manually](#build-document-manually)
* For integrate test, see [Integrate Test](#integrate-test)

## Code Style

We use [Ruff][ruff] for linting, import sorting, and code formatting (configured in `pyproject.toml`).

Our Python API CI would automatically run code style checker and unittest when you submit pull request in
GitHub, you could also run static check locally.

### Code Style Using uv

```shell
uv run ruff format .
uv run ruff check --fix .
```

### Code Style Using pre-commit

We recommend [pre-commit](https://pre-commit.com/) to do the checker mentioned above before you develop locally.
You should install `pre-commit` by running

```shell
python -m pip install pre-commit 
```

in your development environment and then run `pre-commit install` to set up the git hooks scripts. After finish
above steps, each time you run `git commit` or `git push` would run pre-commit check to make basic check before
you create pull requests in GitHub.

### Code Style Manually

If you do not want to use `pre-commit`, you can run these lint commands manually. First install
dependencies for lints

```shell
uv sync --group style
```

```shell
# Run Ruff format
uv run ruff format .

# Run Ruff lint
uv run ruff check .
```

## Build Document

We use [sphinx][sphinx] to build docs. Dolphinscheduler Python API CI would automatically build docs when you submit pull request in
GitHub. You may locally ensure docs could be built successfully in case the failure blocks CI, you can build with uv or manually.

### Build Document Automatically with uv

```shell
uv run make -C docs clean && uv run make -C docs html
```

### Build Document Manually

You can also build docs manually instead of using uv, in this case you should install dependencies first

```shell
uv sync --group doc
```

Then go to document directory and execute the build command

```shell
cd pydolphinscheduler/docs/
make clean && make html
```

## Unit Test

pydolphinscheduler using [pytest][pytest] to test our codebase. GitHub Action will run our test when you create
pull request or commit to dev branch, with python version `3.10|3.11|3.12|3.13|3.14` and operating system `linux|macOS|windows`.

### Unit Test Using uv

You can run all unit tests and check the code coverage via a single command:

```shell
uv run pytest --cov=pydolphinscheduler --cov-report term --cov-report xml:coverage.xml tests/
```

Besides run tests, it will also check the unit test [coverage][coverage] threshold, for now when test cover less than 90%
will fail the coverage, as well as our GitHub Action.

### Unit Test Manually

pydolphinscheduler using [pytest][pytest] to run all tests in directory `tests`. You could run tests by the commands

```shell
uv run pytest --cov=pydolphinscheduler --cov-report term tests/
```

It would not only run unit test but also show each file coverage which cover rate less than 100%, and `TOTAL`
line show you total coverage of you code. If your CI failed with coverage you could go and find some reason by
this command output.

## Integrate Test

Integrate Test is skipped in unit test runs because it needs external environment
including [Docker](https://docs.docker.com/get-docker/) and specific image build by [maven](https://maven.apache.org/install.html).
Here we would show you the step to run integrate test in directory `tests/integration`. There are two ways to run integrate tests.

### Launch Docker Container Locally

```shell
# Clone apache/dolphinscheduler repository
cd <SOMEWHERE-PUT-CODE>
git clone git@github.com:apache/dolphinscheduler.git

# Build apache/dolphinscheduler-standalone-server docker image
./mvnw -B clean install \
    -Dmaven.test.skip \
    -Dmaven.javadoc.skip \
    -Dmaven.checkstyle.skip \
    -Pdocker,release -Ddocker.tag=ci \
    -pl dolphinscheduler-standalone-server -am

# Go to dolphinscheduler-sdk-python root directory and run integrate tests via uv
cd dolphinscheduler-sdk-python
uv run pytest tests/integration/
```

### Start Standalone Server in IntelliJ IDEA

```shell
# Clone apache/dolphinscheduler repository
cd <SOMEWHERE-PUT-CODE>
git clone git@github.com:apache/dolphinscheduler.git

# Run apache/dolphinscheduler's Standalone Server in IntelliJ IDEA according to
# https://dolphinscheduler.apache.org/en-us/docs/dev/user_doc/contribute/development-environment-setup.html

# Go to dolphinscheduler-sdk-python root directory and run integrate tests via uv
skip_launch_docker=true uv run pytest tests/integration/
```

> NOTE: You can also run integrate test via command `python -m pytest tests/integration/` or run them in Pycharm,
> after you start Standalone Server above.

## Add LICENSE When New Dependencies Adding

When you add a new package in pydolphinscheduler, you should also add the package's LICENSE to directory
`licenses`, and also add a short description to `LICENSE` file.

## Update `UPDATING.md` when public class, method or interface is being changed

When you change public class, method or interface, you should change the [UPDATING.md](./UPDATING.md) to notice
users who may use it in other way.

## Reference

[py4j]: https://www.py4j.org/index.html
[pycharm]: https://www.jetbrains.com/pycharm
[idea]: https://www.jetbrains.com/idea/
[all-task]: https://dolphinscheduler.apache.org/en-us/docs/dev/user_doc/guide/task/shell.html
[pytest]: https://docs.pytest.org/en/latest/
[ruff]: https://docs.astral.sh/ruff/
[coverage]: https://coverage.readthedocs.io/en/latest/
[sphinx]: https://www.sphinx-doc.org/en/master
