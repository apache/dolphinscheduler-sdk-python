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

"""Project REST API wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydolphinscheduler.exceptions import PyDSApiException, PyDSAuthException, PyDSNotFoundException

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


class ProjectAPI:
    """REST API operations for DolphinScheduler projects."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def grant_resource(self, project_code: int, resource_type: str, resource_key: str) -> Any:
        """Grant a resource (e.g. WORKER_GROUP, TENANT) to a project (DS 3.4+/dev)."""
        return self.client.request(
            "PUT",
            f"/projects/{project_code}/resource-authorizations/{resource_type}",
            params={"resourceKey": resource_key},
        )

    def create(self, name: str, description: str | None = None) -> dict[str, Any]:
        """Create a new project and grant default worker group & tenant on DS dev."""
        project = self.client.request(
            "POST",
            "/projects",
            data={"projectName": name, "description": description or ""},
        )
        if isinstance(project, dict) and project.get("code") is not None:
            project_code = project["code"]
            for res_type, res_key in (("WORKER_GROUP", "default"), ("TENANT", "-1")):
                try:
                    self.grant_resource(project_code, res_type, res_key)
                except (PyDSNotFoundException, PyDSAuthException, PyDSApiException):
                    pass
        return project

    def list_all(self) -> list[dict[str, Any]]:
        """List all projects accessible to the authenticated user."""
        return self.client.request("GET", "/projects/list") or []

    def get_by_name(self, name: str) -> dict[str, Any] | None:
        """Query a project by exact name, returning None if not found."""
        page = self.client.request(
            "GET",
            "/projects",
            params={"searchVal": name, "pageNo": 1, "pageSize": 100},
        )
        items = page.get("totalList", []) if isinstance(page, dict) else (page or [])
        for item in items:
            if item.get("name") == name:
                return item
        return None

    def get_or_create(self, name: str, description: str | None = None) -> dict[str, Any]:
        """Get an existing project by name or create it if missing."""
        project = self.get_by_name(name)
        if project is not None:
            return project
        return self.create(name, description)

    def update(
        self,
        code: int,
        name: str,
        description: str | None = None,
        user_name: str | None = None,
    ) -> Any:
        """Update an existing project."""
        return self.client.request(
            "PUT",
            f"/projects/{code}",
            data={
                "projectName": name,
                "description": description or "",
                "userName": user_name or self.client.username or "admin",
            },
        )

    def delete(self, code: int) -> Any:
        """Delete a project by code."""
        return self.client.request("DELETE", f"/projects/{code}")
