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

import re
from dataclasses import dataclass
from typing import Literal

_VERSION_PATTERN = re.compile(r"^v?(\d+)\.(\d+)(?:\.\d+)?(?:[-+].*)?$")


@dataclass(frozen=True)
class ApiDialect:
    """Version-specific REST API paths, parameter names, and task contracts."""

    name: str
    workflow_definition_path: str
    start_workflow_path: str
    workflow_definition_code_param: str
    workflow_instance_priority_param: str
    dag_definition_key: str
    workflow_requires_tenant: bool
    fallback_tenant_code: str | None
    query_by_name_requires_tenant: bool
    resource_api_style: Literal["pid", "full_name_tenant", "full_name"]
    sub_workflow_task_type: str
    sub_workflow_code_param: str


DS_3_1 = ApiDialect(
    name="3.1",
    workflow_definition_path="process-definition",
    start_workflow_path="start-process-instance",
    workflow_definition_code_param="processDefinitionCode",
    workflow_instance_priority_param="processInstancePriority",
    dag_definition_key="processDefinition",
    workflow_requires_tenant=True,
    fallback_tenant_code="pydolphin",
    query_by_name_requires_tenant=True,
    resource_api_style="pid",
    sub_workflow_task_type="SUB_PROCESS",
    sub_workflow_code_param="processDefinitionCode",
)

DS_3_2 = ApiDialect(
    name="3.2",
    workflow_definition_path="process-definition",
    start_workflow_path="start-process-instance",
    workflow_definition_code_param="processDefinitionCode",
    workflow_instance_priority_param="processInstancePriority",
    dag_definition_key="processDefinition",
    workflow_requires_tenant=False,
    fallback_tenant_code=None,
    query_by_name_requires_tenant=False,
    resource_api_style="full_name_tenant",
    sub_workflow_task_type="SUB_PROCESS",
    sub_workflow_code_param="processDefinitionCode",
)

DS_3_3 = ApiDialect(
    name="3.3",
    workflow_definition_path="workflow-definition",
    start_workflow_path="start-workflow-instance",
    workflow_definition_code_param="workflowDefinitionCode",
    workflow_instance_priority_param="workflowInstancePriority",
    dag_definition_key="workflowDefinition",
    workflow_requires_tenant=False,
    fallback_tenant_code=None,
    query_by_name_requires_tenant=False,
    resource_api_style="full_name",
    sub_workflow_task_type="SUB_WORKFLOW",
    sub_workflow_code_param="workflowDefinitionCode",
)


def parse_ds_version(version: str) -> tuple[int, int] | None:
    """Parse a DolphinScheduler version string into a ``(major, minor)`` tuple."""
    normalized = version.strip().lower()
    if normalized in ("dev", "latest", "snapshot"):
        return (99, 0)
    match = _VERSION_PATTERN.match(normalized)
    if match is None:
        return None
    return (int(match.group(1)), int(match.group(2)))


def dialect_for_version(version: str) -> ApiDialect:
    """Map a DolphinScheduler version string (>= 2.0) to its :class:`ApiDialect`."""
    parsed = parse_ds_version(version)
    if parsed is None:
        raise ValueError(
            f"Unsupported API dialect or DolphinScheduler version: {version!r}. "
            "Expected 'auto' or a DolphinScheduler version >= 2.0 (e.g. '3.1', '3.2', '3.3', '3.4.3')."
        )
    if parsed < (2, 0):
        raise ValueError(
            f"Unsupported DolphinScheduler version: {version!r}. Minimum supported version is 2.0.0."
        )
    if parsed <= (3, 1):
        return DS_3_1
    if parsed == (3, 2):
        return DS_3_2
    return DS_3_3


def resolve_dialect(name: str | None) -> ApiDialect:
    """Resolve dialect setting ('auto' or a DS version >= 2.0) to an :class:`ApiDialect`."""
    normalized = (name or "auto").strip().lower()
    if normalized in ("auto", ""):
        return DS_3_3
    return dialect_for_version(normalized)
