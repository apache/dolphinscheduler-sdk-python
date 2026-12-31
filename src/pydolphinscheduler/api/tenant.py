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

"""Tenant REST API wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


class TenantAPI:
    """REST API operations for DolphinScheduler tenants."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def create(
        self,
        tenant_code: str,
        description: str | None = None,
        queue_id: int = 1,
    ) -> dict[str, Any]:
        """Create a tenant."""
        return self.client.request(
            "POST",
            "/tenants",
            data={
                "tenantCode": tenant_code,
                "queueId": queue_id,
                "description": description or "",
            },
        )

    def list_all(self) -> list[dict[str, Any]]:
        """List all tenants."""
        return self.client.request("GET", "/tenants/list") or []

    def get_by_code(self, tenant_code: str) -> dict[str, Any] | None:
        """Get a tenant by tenantCode, returning None if not found."""
        for tenant in self.list_all():
            if tenant.get("tenantCode") == tenant_code:
                return tenant
        return None

    def update(
        self,
        tenant_id: int,
        tenant_code: str,
        description: str | None = None,
        queue_id: int = 1,
    ) -> Any:
        """Update a tenant by ID."""
        return self.client.request(
            "PUT",
            f"/tenants/{tenant_id}",
            data={
                "tenantCode": tenant_code,
                "queueId": queue_id,
                "description": description or "",
            },
        )

    def delete(self, tenant_id: int) -> Any:
        """Delete a tenant by ID."""
        return self.client.request("DELETE", f"/tenants/{tenant_id}")
