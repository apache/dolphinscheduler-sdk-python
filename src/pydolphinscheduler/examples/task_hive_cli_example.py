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

# [start workflow_declare]
"""A example workflow for task hive cli."""

from pydolphinscheduler.core.workflow import Workflow
from pydolphinscheduler.tasks.hive_cli import HiveCli, HiveCliTaskExecutionType

with Workflow(name="task_hive_cli_example") as workflow:
    task = HiveCli(
        name="task_hive_cli",
        hive_sql_script="show databases;",
        hive_cli_task_execution_type=HiveCliTaskExecutionType.FROM_SCRIPT,
        hive_cli_options="--verbose",
    )
    workflow.run()
# [end workflow_declare]
