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

"""DolphinScheduler Tenant object."""

from __future__ import annotations

from pydolphinscheduler import configuration
from pydolphinscheduler.client import DolphinClient, get_default_client
from pydolphinscheduler.models import BaseSide


class Tenant(BaseSide):
    """DolphinScheduler Tenant object."""

    def __init__(
        self,
        name: str = configuration.USER_TENANT,
        queue: str = configuration.WORKFLOW_QUEUE,
        description: str | None = None,
        tenant_id: int | None = None,
        code: str | None = None,
        user_name: str | None = None,
        client: DolphinClient | None = None,
    ):
        super().__init__(name, description)
        self.tenant_id = tenant_id
        self.queue = queue
        self.code = code
        self.user_name = user_name
        self._client = client

    def _api(self):
        return (self._client or get_default_client()).tenants

    def create_if_not_exists(
        self, queue_name: str | None = None, user=configuration.USER_NAME
    ) -> None:
        """Create Tenant if not exists."""
        tenant = self._api().get_by_code(self.name)
        if tenant is None:
            tenant = self._api().create(self.name, self.description)
        self.tenant_id = tenant.get("id")
        self.code = tenant.get("tenantCode")

    @classmethod
    def get_tenant(cls, code: str, client: DolphinClient | None = None) -> Tenant:
        """Get Tenant by code."""
        tenant = (client or get_default_client()).tenants.get_by_code(code)
        if tenant is None:
            return cls()
        return cls(
            name=tenant.get("tenantCode"),
            description=tenant.get("description"),
            tenant_id=tenant.get("id"),
            code=tenant.get("tenantCode"),
            queue=tenant.get("queueId"),
        )

    def update(
        self, user=configuration.USER_NAME, code=None, queue_id=None, description=None
    ) -> None:
        """Update Tenant."""
        self._api().update(self.tenant_id, code, description)
        self.queue = str(queue_id) if queue_id is not None else self.queue
        self.code = code
        self.description = description

    def delete(self) -> None:
        """Delete Tenant."""
        self._api().delete(self.tenant_id)
        self.delete_all()
