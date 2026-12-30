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

"""Resource REST API wrapper."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any

from pydolphinscheduler.exceptions import PyDSNotFoundException

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


def _flatten_resource_tree(nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten nested ResourceComponent tree nodes."""
    result: list[dict[str, Any]] = []
    for node in nodes:
        result.append(node)
        children = node.get("children")
        if isinstance(children, list) and children:
            result.extend(_flatten_resource_tree(children))
    return result


class ResourceAPI:
    """REST API operations for DolphinScheduler resources."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def list_files(self, resource_type: str = "FILE", full_name: str = "") -> list[dict[str, Any]]:
        """List resources by type across all DolphinScheduler versions."""
        dialect = self.client.ensure_dialect()
        params: dict[str, Any] = {"type": resource_type}
        if dialect.resource_api_style == "full_name_tenant":
            params["fullName"] = full_name
        nodes = self.client.request("GET", "/resources/list", params=params) or []
        return _flatten_resource_tree(nodes)

    def get_file_info(self, full_name: str) -> dict[str, Any]:
        """Get resource metadata by fullName or name."""
        for item in self.list_files("FILE"):
            if (
                item.get("fullName") == full_name
                or item.get("fileName") == full_name
                or item.get("name") == full_name
            ):
                return item
        raise PyDSNotFoundException(f"Can not find valid resource by name {full_name}")

    def _resolve_parent_pid(self, parent_dir: str) -> int:
        """Resolve parent directory ID for DS <= 3.1 resource creation (-1 for root)."""
        if parent_dir in ("", "/", "."):
            return -1
        normalized = "/" + parent_dir.strip("/")
        for node in self.list_files("FILE"):
            node_full = str(node.get("fullName") or "").rstrip("/")
            if (node_full == normalized or node.get("name") == normalized.lstrip("/")) and "id" in node:
                return int(node["id"])
        raise PyDSNotFoundException(f"Can not find parent directory {parent_dir!r} in resources")

    def create_or_update(
        self,
        full_name: str,
        content: str,
        tenant_code: str = "default",
    ) -> Any:
        """Create or update a text resource file."""
        dialect = self.client.ensure_dialect()
        try:
            existing = self.get_file_info(full_name)
            if dialect.resource_api_style == "pid":
                return self.client.request(
                    "PUT",
                    f"/resources/{existing['id']}/update-content",
                    data={"content": content},
                )
            if dialect.resource_api_style == "full_name_tenant":
                return self.client.request(
                    "PUT",
                    "/resources/update-content",
                    data={
                        "fullName": existing.get("fullName", full_name),
                        "tenantCode": tenant_code,
                        "content": content,
                    },
                )
            return self.client.request(
                "PUT",
                "/resources/update-content",
                data={"fullName": full_name, "content": content},
            )
        except PyDSNotFoundException:
            path = PurePosixPath(full_name)
            parent = str(path.parent)
            if parent == ".":
                parent = "/"
            suffix = path.suffix.lstrip(".")
            stem = path.stem if suffix else path.name
            data: dict[str, Any] = {
                "type": "FILE",
                "fileName": stem,
                "suffix": suffix,
                "content": content,
                "currentDir": parent,
            }
            if dialect.resource_api_style == "pid":
                data["pid"] = self._resolve_parent_pid(parent)
            return self.client.request(
                "POST",
                "/resources/online-create",
                data=data,
            )
