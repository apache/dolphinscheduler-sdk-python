# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

"""Test whether examples DAG can be submitted via DolphinScheduler REST API."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from pydolphinscheduler.client import DolphinClient
from tests.testing.constants import ignore_exec_examples
from tests.testing.path import path_example

EXAMPLE_REQUIRED_TASK_TYPES = {
    "task_condition_example": "CONDITIONS",
    "task_dvc_example": "DVC",
    "task_mlflow_example": "MLFLOW",
    "task_openmldb_example": "OPENMLDB",
    "task_python_example": "PYTHON",
    "task_sagemaker_example": "SAGEMAKER",
    "task_switch_example": "SWITCH",
}

# DS 3.0.6 standalone lacks SageMaker/MLflow/DVC/OpenMLDB plugins and requires a bound tenant for sub-workflow run.
DS_3_0_UNSUPPORTED_EXAMPLES = {
    "task_dvc_example",
    "task_mlflow_example",
    "task_openmldb_example",
    "task_sagemaker_example",
    "task_sub_workflow_example",
}


@pytest.fixture(scope="module")
def supported_task_types() -> set[str] | None:
    """Query supported task types from the running DolphinScheduler server once."""
    with DolphinClient() as client:
        return client.get_supported_task_types()


@pytest.mark.parametrize(
    "example_path",
    [path for path in path_example.iterdir() if path.is_file() and path.stem not in ignore_exec_examples],
)
def test_exec_white_list_example(example_path: Path, supported_task_types: set[str] | None):
    """Test execute examples and submit DAG via DolphinScheduler REST API."""
    required_type = EXAMPLE_REQUIRED_TASK_TYPES.get(example_path.stem)
    if supported_task_types is not None and required_type and required_type not in supported_task_types:
        pytest.skip(f"Task type {required_type} not supported by target DolphinScheduler server")
    if supported_task_types is None and example_path.stem in DS_3_0_UNSUPPORTED_EXAMPLES:
        pytest.skip(f"{example_path.stem} requires DolphinScheduler >= 3.1")

    res = subprocess.run(
        [sys.executable, str(example_path)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        tail = "\n".join(res.stderr.splitlines()[-15:])
        raise RuntimeError(f"Run example {example_path.stem} failed:\n{tail}")


def test_exec_multiple_times():
    """Test whether process definition can be executed more than one times."""
    tutorial_path = path_example.joinpath("tutorial.py")
    time = 0
    while time < 3:
        res = subprocess.run(
            [sys.executable, str(tutorial_path)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            tail = "\n".join(res.stderr.splitlines()[-15:])
            raise RuntimeError(f"Run example {tutorial_path.stem} failed:\n{tail}")
        time += 1
