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

"""Task sub workflow."""

from __future__ import annotations

from typing import Any

from pydolphinscheduler.client.dialect import DS_3_3, ApiDialect
from pydolphinscheduler.constants import TaskType
from pydolphinscheduler.core.task import BatchTask
from pydolphinscheduler.exceptions import PyDSWorkflowNotAssignException


class SubWorkflow(BatchTask):
    """Task SubWorkflow object, declare behavior for SubWorkflow task to dolphinscheduler."""

    _task_custom_attr = {"workflow_definition_code"}

    def __init__(self, name: str, workflow_name: str, *args, **kwargs):
        super().__init__(name, TaskType.SUB_WORKFLOW, *args, **kwargs)
        self.workflow_name = workflow_name

    @property
    def _active_dialect(self) -> ApiDialect:
        if self.workflow is not None:
            return self.workflow.client.dialect
        return DS_3_3

    @property
    def task_type(self) -> str:
        """Return version-appropriate task type (``SUB_PROCESS`` on <=3.2, ``SUB_WORKFLOW`` on 3.3+)."""
        return self._active_dialect.sub_workflow_task_type

    @task_type.setter
    def task_type(self, value: str) -> None:
        self._task_type = value

    @property
    def task_params(self) -> dict[str, Any]:
        """Return task parameters with version-appropriate sub-workflow code key."""
        params = super().task_params
        code_key = self._active_dialect.sub_workflow_code_param
        if code_key != "workflowDefinitionCode" and "workflowDefinitionCode" in params:
            params = dict(params)
            params[code_key] = params.pop("workflowDefinitionCode")
        return params

    @property
    def workflow_definition_code(self) -> str:
        """Get workflow code, a wrapper for :func:`get_workflow_info`.

        We can not change this function name to workflow_code, because it is a keyword used in
        dolphinscheduler itself.
        """
        return self.get_workflow_info(self.workflow_name).get("code")

    def get_workflow_info(self, workflow_name: str) -> dict:
        """Get workflow info from REST API, contains workflow id, name, code."""
        if not self.workflow:
            raise PyDSWorkflowNotAssignException("Workflow must be provider for task SubWorkflow.")
        return self.workflow.client.workflows.get_workflow_info(
            self.workflow.project.name,
            workflow_name,
        )
