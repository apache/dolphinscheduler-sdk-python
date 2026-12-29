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

    def list_files(self, resource_type: str = "FILE") -> list[dict[str, Any]]:
        """List resources by type."""
        nodes = (
            self.client.request(
                "GET", "/resources/list", params={"type": resource_type}
            )
            or []
        )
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

    def create_or_update(self, full_name: str, content: str) -> Any:
        """Create or update a text resource file."""
        try:
            self.get_file_info(full_name)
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
            return self.client.request(
                "POST",
                "/resources/online-create",
                data={
                    "type": "FILE",
                    "fileName": stem,
                    "suffix": suffix,
                    "content": content,
                    "currentDir": parent,
                },
            )
