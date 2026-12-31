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

# Release

**PyDolphinScheduler** is published directly to [PyPI](https://pypi.org/project/apache-dolphinscheduler/) and [GitHub Releases](https://github.com/apache/dolphinscheduler-sdk-python/releases).

## Prepare

* Update `UPDATING.md` (e.g., move changes under `## Main` to `## <VERSION>`).
* If the supported DolphinScheduler range or `ApiDialect` milestones changed, update `docs/source/architecture.rst`, `docs/source/start.rst`, and `README.md`.
* Run checks and tests locally:
  ```shell
  uv run ruff format --check . && \
  uv run ruff check . && \
  uv run pytest --cov=pydolphinscheduler tests/ && \
  uv run sphinx-build -M html docs/source docs/build -W
  ```
* (Optional) Run integration tests against a running DolphinScheduler server:
  ```shell
  skip_launch_docker=true uv run pytest tests/integration/
  ```

## Bump Version, Tag, and Build

We use [uv](https://docs.astral.sh/uv/) to bump the version and build distributions.

```shell
VERSION=<VERSION>  # The version to release, e.g. 5.0.0
REMOTE=<REMOTE>    # The git remote name, e.g. upstream or origin

# Bump version and commit on a release branch (open a PR to merge into main)
uv version "${VERSION}"
git commit -am "Release v${VERSION}"

# Tag and push only the release tag
git tag -a "${VERSION}" -m "Release v${VERSION}"
git push "${REMOTE}" "refs/tags/${VERSION}"
git push origin HEAD:release/"${VERSION}"  # then open a PR to main

# Clean and build sdist + wheel
rm -rf dist && uv build
```

## Publish to PyPI

### Publish directly to PyPI

```shell
uv publish dist/*
```

Verify the package on [PyPI](https://pypi.org/project/apache-dolphinscheduler/) and test installing it:

```shell
python3 -m pip install --upgrade apache-dolphinscheduler
```

### (Optional) Test on TestPyPI first

If you want to verify the distribution on [TestPyPI](https://test.pypi.org/project/apache-dolphinscheduler/) before publishing to PyPI:

```shell
uv publish --publish-url https://test.pypi.org/legacy/ dist/*
python3 -m pip install --index-url https://test.pypi.org/simple/ --no-deps apache-dolphinscheduler
```

## Create GitHub Release

Go to the [GitHub releases page](https://github.com/apache/dolphinscheduler-sdk-python/releases) and publish a release for tag `${VERSION}` (you can auto-generate release notes from the tag).

## Post-Release (Optional)

Bump `pyproject.toml` to the next development version on `main`:

```shell
NEXT_DEV_VERSION=<NEXT_DEV_VERSION>  # e.g. 5.1.0.dev0
git checkout -b "chore/bump-${NEXT_DEV_VERSION}"
uv version "${NEXT_DEV_VERSION}"
git commit -am "Bump version to ${NEXT_DEV_VERSION}"
git push origin "chore/bump-${NEXT_DEV_VERSION}"  # then open a PR to main
```
