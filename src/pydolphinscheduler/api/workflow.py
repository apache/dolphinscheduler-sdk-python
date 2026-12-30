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

"""Workflow, task definition, schedule, and executor REST API wrapper."""

from __future__ import annotations

from logging import getLogger
from typing import TYPE_CHECKING, Any

from pydolphinscheduler.exceptions import (
    PyDSApiException,
    PyDSAuthException,
    PyDSNotFoundException,
)

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient

logger = getLogger(__name__)


def _normalize_release_state(release_state: int | str | None) -> str:
    """Normalize release_state (0/1 or offline/online) to 'ONLINE'/'OFFLINE'."""
    if isinstance(release_state, int):
        return "ONLINE" if release_state == 1 else "OFFLINE"
    if isinstance(release_state, str):
        upper = release_state.strip().upper()
        if upper in ("1", "ONLINE"):
            return "ONLINE"
        if upper in ("0", "OFFLINE"):
            return "OFFLINE"
    return "ONLINE"


def _extract_wf_obj(dag_data: dict[str, Any]) -> dict[str, Any]:
    """Extract workflow/process definition object from DagData payload."""
    for key in ("workflowDefinition", "processDefinition"):
        if key in dag_data and isinstance(dag_data[key], dict):
            return dag_data[key]
    return dag_data


class WorkflowAPI:
    """REST API orchestration for DolphinScheduler workflows and schedules."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def _resolve_tenant_code(self, tenant_code: str, fallback_tenant: str) -> str:
        """Resolve a valid tenantCode when the dialect rejects or ignores 'default'."""
        if tenant_code != "default":
            return tenant_code
        try:
            current_user = self.client.users.get_current() or {}
            user_tenant_id = current_user.get("tenantId") or 0
            tenants = self.client.tenants.list_all()
            if user_tenant_id > 0:
                for t in tenants:
                    if t.get("id") == user_tenant_id and t.get("tenantCode"):
                        return str(t["tenantCode"])
            for t in tenants:
                code = t.get("tenantCode")
                if code and code != "default":
                    return str(code)
            created = self.client.tenants.create(
                fallback_tenant,
                "default tenant for pydolphinscheduler",
            )
            if isinstance(created, dict) and created.get("tenantCode"):
                return str(created["tenantCode"])
            return fallback_tenant
        except (PyDSAuthException, PyDSNotFoundException, PyDSApiException):
            return tenant_code

    def get_by_name(self, project_code: int, name: str) -> dict[str, Any] | None:
        """Query workflow DagData by name, returning None if it does not exist."""
        try:
            return self.client.request_with_dialect(
                "GET",
                lambda d: f"/projects/{project_code}/{d.workflow_definition_path}/query-by-name",
                params_fn=lambda _d: {"name": name},
            )
        except PyDSAuthException:
            raise
        except PyDSNotFoundException:
            return None
        except PyDSApiException as exc:
            logger.warning("get_by_name(%s, %s) returned API error: %s", project_code, name, exc)
            if not self.client.ensure_dialect().query_by_name_requires_tenant:
                return None
            try:
                page = self.client.request_with_dialect(
                    "GET",
                    lambda d: f"/projects/{project_code}/{d.workflow_definition_path}",
                    params_fn=lambda _d: {"searchVal": name, "pageNo": 1, "pageSize": 100},
                )
                items = page.get("totalList", []) if isinstance(page, dict) else (page or [])
                for item in items:
                    if item.get("name") == name and item.get("code") is not None:
                        wf_code = item["code"]
                        return self.client.request_with_dialect(
                            "GET",
                            lambda d: f"/projects/{project_code}/{d.workflow_definition_path}/{wf_code}",
                        )
            except (PyDSNotFoundException, PyDSApiException):
                pass
            return None

    def gen_task_codes(self, project_code: int, gen_num: int = 1) -> list[int]:
        """Generate task definition codes via REST API."""
        return (
            self.client.request(
                "GET",
                f"/projects/{project_code}/task-definition/gen-task-codes",
                params={"genNum": gen_num},
            )
            or []
        )

    def get_code_and_version(self, project_name: str, workflow_name: str, task_name: str) -> dict[str, int]:
        """Resolve existing task code/version or generate a new task code."""
        project = self.client.projects.get_or_create(project_name)
        project_code = project["code"]

        dag_data = self.get_by_name(project_code, workflow_name)
        if dag_data is not None:
            for task_def in dag_data.get("taskDefinitionList") or []:
                if task_def.get("name") == task_name:
                    return {
                        "code": task_def["code"],
                        "version": task_def["version"],
                    }

        codes = self.gen_task_codes(project_code, 1)
        return {"code": codes[0], "version": 0}

    def release(self, project_code: int, workflow_code: int, release_state: str) -> Any:
        """Set workflow release state ('ONLINE' or 'OFFLINE')."""
        return self.client.request_with_dialect(
            "POST",
            lambda d: f"/projects/{project_code}/{d.workflow_definition_path}/{workflow_code}/release",
            data_fn=lambda _d: {"releaseState": release_state},
        )

    def _create_or_update_schedule(
        self,
        project_code: int,
        workflow_code: int,
        schedule: str,
        online_schedule: bool,
        worker_group: str,
        warning_type: str,
        warning_group_id: int,
        tenant_code: str,
    ) -> None:
        """Create or update workflow schedule and optionally bring it online."""
        page = self.client.request_with_dialect(
            "GET",
            lambda _d: f"/projects/{project_code}/schedules",
            params_fn=lambda d: {
                d.workflow_definition_code_param: workflow_code,
                "pageNo": 1,
                "pageSize": 10,
            },
        )
        total_list = page.get("totalList", []) if isinstance(page, dict) else (page or [])
        if not total_list:
            self.release(project_code, workflow_code, "ONLINE")
            created = self.client.request_with_dialect(
                "POST",
                lambda _d: f"/projects/{project_code}/schedules",
                data_fn=lambda d: {
                    d.workflow_definition_code_param: workflow_code,
                    "schedule": schedule,
                    "warningType": warning_type,
                    "warningGroupId": warning_group_id,
                    "failureStrategy": "CONTINUE",
                    "workerGroup": worker_group,
                    "tenantCode": tenant_code,
                    "environmentCode": -1,
                    d.workflow_instance_priority_param: "MEDIUM",
                },
            )
            schedule_id = created["id"]
        else:
            schedule_id = total_list[0]["id"]
            self.release(project_code, workflow_code, "OFFLINE")
            self.client.request_with_dialect(
                "PUT",
                lambda _d: f"/projects/{project_code}/schedules/{schedule_id}",
                data_fn=lambda d: {
                    "schedule": schedule,
                    "warningType": warning_type,
                    "warningGroupId": warning_group_id,
                    "failureStrategy": "CONTINUE",
                    "workerGroup": worker_group,
                    "tenantCode": tenant_code,
                    "environmentCode": -1,
                    d.workflow_instance_priority_param: "MEDIUM",
                },
            )

        if online_schedule:
            self.release(project_code, workflow_code, "ONLINE")
            self.client.request(
                "POST",
                f"/projects/{project_code}/schedules/{schedule_id}/online",
            )

    def create_or_update_workflow(
        self,
        project_name: str,
        name: str,
        description: str,
        global_params: str,
        warning_type: str,
        warning_group_id: int,
        execution_type: str,
        timeout: int,
        worker_group: str,
        release_state: int | str,
        task_relation_json: str,
        task_definition_json: str,
        schedule: str | None = None,
        online_schedule: bool | None = None,
        other_params_json: str | None = None,
        tenant_code: str = "default",
    ) -> int:
        """Idempotently create or update a workflow definition and its schedule."""
        project = self.client.projects.get_or_create(project_name)
        project_code = project["code"]

        dialect = self.client.ensure_dialect()
        if dialect.fallback_tenant_code:
            tenant_code = self._resolve_tenant_code(tenant_code, dialect.fallback_tenant_code)

        exec_type = (execution_type or "PARALLEL").upper()
        target_release = _normalize_release_state(release_state)

        existing = self.get_by_name(project_code, name)
        if existing is not None:
            wf_obj = _extract_wf_obj(existing)
            wf_code = wf_obj["code"]
            if wf_obj.get("releaseState") == "ONLINE":
                self.release(project_code, wf_code, "OFFLINE")
            self.client.request_with_dialect(
                "PUT",
                lambda d: f"/projects/{project_code}/{d.workflow_definition_path}/{wf_code}",
                data_fn=lambda d: {
                    "name": name,
                    "description": description,
                    "globalParams": global_params,
                    "timeout": timeout,
                    "taskRelationJson": task_relation_json,
                    "taskDefinitionJson": task_definition_json,
                    "executionType": exec_type,
                    "releaseState": "OFFLINE",
                    **({"tenantCode": tenant_code} if d.workflow_requires_tenant else {}),
                },
            )
        else:
            created = self.client.request_with_dialect(
                "POST",
                lambda d: f"/projects/{project_code}/{d.workflow_definition_path}",
                data_fn=lambda d: {
                    "name": name,
                    "description": description,
                    "globalParams": global_params,
                    "timeout": timeout,
                    "taskRelationJson": task_relation_json,
                    "taskDefinitionJson": task_definition_json,
                    "otherParamsJson": other_params_json,
                    "executionType": exec_type,
                    **({"tenantCode": tenant_code} if d.workflow_requires_tenant else {}),
                },
            )
            wf_code = created["code"]

        if schedule is not None:
            self._create_or_update_schedule(
                project_code=project_code,
                workflow_code=wf_code,
                schedule=schedule,
                online_schedule=bool(online_schedule),
                worker_group=worker_group,
                warning_type=warning_type,
                warning_group_id=warning_group_id,
                tenant_code=tenant_code,
            )

        self.release(project_code, wf_code, target_release)
        return wf_code

    def exec_workflow_instance(
        self,
        project_name: str,
        workflow_name: str,
        worker_group: str = "default",
        warning_type: str = "NONE",
        warning_group_id: int = 0,
        tenant_code: str = "default",
    ) -> Any:
        """Ensure workflow is online and trigger a workflow instance."""
        project = self.client.projects.get_by_name(project_name)
        if project is None:
            raise PyDSNotFoundException(f"Can not find valid project by name {project_name}")
        project_code = project["code"]
        dag_data = self.get_by_name(project_code, workflow_name)
        if dag_data is None:
            raise PyDSNotFoundException(f"Can not find valid workflow by name {workflow_name}")
        wf_code = _extract_wf_obj(dag_data)["code"]
        self.release(project_code, wf_code, "ONLINE")

        return self.client.request_with_dialect(
            "POST",
            lambda d: f"/projects/{project_code}/executors/{d.start_workflow_path}",
            data_fn=lambda d: {
                d.workflow_definition_code_param: wf_code,
                "scheduleTime": "",
                "failureStrategy": "CONTINUE",
                "taskDependType": "TASK_POST",
                "execType": "START_PROCESS",
                "warningType": warning_type,
                "warningGroupId": warning_group_id,
                "workerGroup": worker_group,
                "tenantCode": tenant_code,
                "dryRun": 0,
            },
        )

    def get_workflow_info(self, project_name: str, workflow_name: str) -> dict[str, Any]:
        """Get workflow metadata and ensure it is online (for SubWorkflow)."""
        project = self.client.projects.get_by_name(project_name)
        if project is None:
            raise PyDSNotFoundException(f"Can not find valid project by name {project_name}")
        project_code = project["code"]
        dag_data = self.get_by_name(project_code, workflow_name)
        if dag_data is None:
            raise PyDSNotFoundException(f"Can not find valid workflow by name {workflow_name}")
        wf_obj = _extract_wf_obj(dag_data)
        self.release(project_code, wf_obj["code"], "ONLINE")
        return {
            "id": wf_obj.get("id"),
            "name": wf_obj.get("name"),
            "code": wf_obj["code"],
        }

    def get_dependent_info(
        self,
        project_name: str,
        workflow_name: str,
        task_name: str | None = None,
    ) -> dict[str, Any]:
        """Get project, workflow, and optional task codes (for Dependent)."""
        project = self.client.projects.get_by_name(project_name)
        if project is None:
            raise PyDSNotFoundException(f"Can not find valid project by name {project_name}")
        project_code = project["code"]
        dag_data = self.get_by_name(project_code, workflow_name)
        if dag_data is None:
            raise PyDSNotFoundException(f"Can not find valid workflow by name {workflow_name}")
        wf_code = _extract_wf_obj(dag_data)["code"]
        result: dict[str, Any] = {
            "projectCode": project_code,
            "workflowDefinitionCode": wf_code,
        }
        if task_name is not None:
            for task_def in dag_data.get("taskDefinitionList") or []:
                if task_def.get("name") == task_name:
                    result["taskDefinitionCode"] = task_def["code"]
                    break
        return result
