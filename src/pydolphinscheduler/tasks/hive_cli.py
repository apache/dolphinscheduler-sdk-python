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

"""Task hive cli."""

from __future__ import annotations

from pydolphinscheduler.constants import TaskType
from pydolphinscheduler.core.task import BatchTask
from pydolphinscheduler.exceptions import PyDSParamException


class HiveCliTaskExecutionType:
    """Hive CLI task execution type."""

    FROM_SCRIPT = "FROM_SCRIPT"
    FROM_FILE = "FROM_FILE"


class HiveCli(BatchTask):
    """Task Hive CLI object, declare behavior for Hive CLI task to dolphinscheduler.

    :param name: task name for this task
    :param hive_sql_script: Hive SQL script to execute, used when ``hive_cli_task_execution_type``
        is ``HiveCliTaskExecutionType.FROM_SCRIPT``.
    :param hive_cli_task_execution_type: how to execute Hive SQL, ``FROM_SCRIPT`` for inline SQL script
        or ``FROM_FILE`` for SQL files from ``resource_list``. Default is ``FROM_SCRIPT``.
    :param hive_cli_options: extra options for the Hive CLI command, such as ``--verbose``.
    """

    _task_custom_attr = {
        "hive_cli_task_execution_type",
        "hive_sql_script",
        "hive_cli_options",
    }

    ext: set = {".sql"}
    ext_attr: str = "_hive_sql_script"

    def __init__(
        self,
        name: str,
        hive_sql_script: str | None = None,
        hive_cli_task_execution_type: str | None = HiveCliTaskExecutionType.FROM_SCRIPT,
        hive_cli_options: str | None = None,
        *args,
        **kwargs,
    ):
        if hive_cli_task_execution_type not in (
            HiveCliTaskExecutionType.FROM_SCRIPT,
            HiveCliTaskExecutionType.FROM_FILE,
        ):
            raise PyDSParamException(
                "Parameter hive_cli_task_execution_type %s not support.",
                hive_cli_task_execution_type,
            )
        self._hive_sql_script = hive_sql_script
        super().__init__(name, TaskType.HIVECLI, *args, **kwargs)
        self.hive_cli_task_execution_type = hive_cli_task_execution_type
        self.hive_cli_options = hive_cli_options
