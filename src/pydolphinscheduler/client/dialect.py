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

"""API dialect definitions for DolphinScheduler version compatibility."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ApiDialect:
    """Version-specific REST API paths and parameter names."""

    name: str
    workflow_definition_path: str
    start_workflow_path: str
    workflow_definition_code_param: str
    workflow_instance_priority_param: str
    dag_definition_key: str


V4_DIALECT = ApiDialect(
    name="v4",
    workflow_definition_path="workflow-definition",
    start_workflow_path="start-workflow-instance",
    workflow_definition_code_param="workflowDefinitionCode",
    workflow_instance_priority_param="workflowInstancePriority",
    dag_definition_key="workflowDefinition",
)

V3_DIALECT = ApiDialect(
    name="v3",
    workflow_definition_path="process-definition",
    start_workflow_path="start-process-instance",
    workflow_definition_code_param="processDefinitionCode",
    workflow_instance_priority_param="processInstancePriority",
    dag_definition_key="processDefinition",
)


def resolve_dialect(name: str | None) -> ApiDialect:
    """Resolve dialect name ('auto', 'v4', 'v3') to an :class:`ApiDialect`."""
    normalized = (name or "auto").strip().lower()
    if normalized == "v3":
        return V3_DIALECT
    if normalized in ("v4", "auto"):
        return V4_DIALECT
    raise ValueError(
        f"Unsupported API dialect: {name!r}. Expected 'auto', 'v4', or 'v3'."
    )
