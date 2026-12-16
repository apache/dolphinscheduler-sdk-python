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

"""Test Task Hive CLI."""

from unittest.mock import patch

import pytest

from pydolphinscheduler.exceptions import PyDSParamException
from pydolphinscheduler.tasks.hive_cli import HiveCli, HiveCliTaskExecutionType


@pytest.mark.parametrize(
    "attr, expect",
    [
        (
            {
                "hive_sql_script": "show databases;",
                "hive_cli_task_execution_type": HiveCliTaskExecutionType.FROM_SCRIPT,
                "hive_cli_options": "--verbose",
            },
            {
                "hiveSqlScript": "show databases;",
                "hiveCliTaskExecutionType": HiveCliTaskExecutionType.FROM_SCRIPT,
                "hiveCliOptions": "--verbose",
                "localParams": [],
                "resourceList": [],
                "dependence": {},
                "waitStartTimeout": {},
                "conditionResult": {"successNode": [""], "failedNode": [""]},
            },
        ),
        (
            {
                "hive_cli_task_execution_type": HiveCliTaskExecutionType.FROM_FILE,
            },
            {
                "hiveSqlScript": None,
                "hiveCliTaskExecutionType": HiveCliTaskExecutionType.FROM_FILE,
                "hiveCliOptions": None,
                "localParams": [],
                "resourceList": [],
                "dependence": {},
                "waitStartTimeout": {},
                "conditionResult": {"successNode": [""], "failedNode": [""]},
            },
        ),
    ],
)
@patch(
    "pydolphinscheduler.core.task.Task.gen_code_and_version",
    return_value=(123, 1),
)
def test_property_task_params(mock_code_version, attr, expect):
    """Test Hive CLI task property."""
    task = HiveCli("test-hive-cli-task-params", **attr)
    assert expect == task.task_params


@patch(
    "pydolphinscheduler.core.task.Task.gen_code_and_version",
    return_value=(123, 1),
)
def test_hive_cli_invalid_execution_type(mock_code_version):
    """Test Hive CLI task with unsupported execution type."""
    with pytest.raises(PyDSParamException):
        HiveCli(
            name="test-hive-cli-invalid",
            hive_cli_task_execution_type="UNSUPPORTED",
        )
