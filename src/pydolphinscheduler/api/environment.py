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

"""Environment REST API wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydolphinscheduler.exceptions import PyDSNotFoundException

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


class EnvironmentAPI:
    """REST API operations for DolphinScheduler environments."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def list_all(self) -> list[dict[str, Any]]:
        """List all configured environments."""
        return self.client.request("GET", "/environment/query-environment-list") or []

    def get_code_by_name(self, name: str) -> int:
        """Resolve environment name to its numeric code."""
        for env in self.list_all():
            if env.get("name") == name:
                return env["code"]
        raise PyDSNotFoundException(f"Can not find valid environment by name {name}")
