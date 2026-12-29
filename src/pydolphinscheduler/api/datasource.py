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

"""Datasource REST API wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydolphinscheduler.exceptions import PyDSNotFoundException, PyDSParamException

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


class DatasourceAPI:
    """REST API operations for DolphinScheduler datasources."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def get_by_name(
        self, name: str, datasource_type: str | None = None
    ) -> dict[str, Any]:
        """Get a single datasource by name and optional type."""
        page = self.client.request(
            "GET",
            "/datasources",
            params={"searchVal": name, "pageNo": 1, "pageSize": 100},
        )
        items = page.get("totalList", []) if isinstance(page, dict) else (page or [])
        matches = [
            item
            for item in items
            if item.get("name") == name
            and (
                datasource_type is None
                or str(item.get("type", "")).upper() == datasource_type.upper()
            )
        ]
        if not matches:
            raise PyDSNotFoundException(
                f"Can not find any datasource by name {name}"
                + (f" and type {datasource_type}" if datasource_type else "")
            )
        if len(matches) > 1:
            raise PyDSParamException(f"Get more than one datasource by name {name}")
        return matches[0]
