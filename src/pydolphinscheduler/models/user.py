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

"""DolphinScheduler User object."""

from __future__ import annotations

from pydolphinscheduler import configuration
from pydolphinscheduler.client import DolphinClient, get_default_client
from pydolphinscheduler.models import BaseSide, Tenant


class User(BaseSide):
    """DolphinScheduler User object."""

    _KEY_ATTR = {
        "name",
        "password",
        "email",
        "phone",
        "tenant",
        "queue",
        "status",
    }

    def __init__(
        self,
        name: str,
        password: str | None = configuration.USER_PASSWORD,
        email: str | None = configuration.USER_EMAIL,
        phone: str | None = configuration.USER_PHONE,
        tenant: str | None = configuration.USER_TENANT,
        queue: str | None = configuration.WORKFLOW_QUEUE,
        status: int | None = configuration.USER_STATE,
        client: DolphinClient | None = None,
    ):
        super().__init__(name)
        self.user_id: int | None = None
        self.password = password
        self.email = email
        self.phone = phone
        self.tenant = tenant
        self.queue = queue
        self.status = status
        self._client = client

    def _get_client(self) -> DolphinClient:
        return self._client or get_default_client()

    def create_tenant_if_not_exists(self) -> int | None:
        """Create tenant object if not exists and return tenant_id."""
        tenant = Tenant(name=self.tenant, queue=self.queue, client=self._client)
        tenant.create_if_not_exists(self.queue)
        return tenant.tenant_id

    def create_if_not_exists(self, **kwargs):
        """Create User if not exists."""
        tenant_id = self.create_tenant_if_not_exists() or 0
        client = self._get_client()
        page = client.users.list_paging(search_val=self.name)
        items = page.get("totalList", []) if isinstance(page, dict) else (page or [])
        for existing in items:
            if existing.get("userName") == self.name:
                self.user_id = existing.get("id")
                return
        user = client.users.create(
            user_name=self.name,
            user_password=self.password,
            email=self.email,
            tenant_id=tenant_id,
            phone=self.phone,
            state=self.status,
        )
        self.user_id = user.get("id")

    @classmethod
    def get_user(cls, user_id: int, client: DolphinClient | None = None) -> User:
        """Get User."""
        user = (client or get_default_client()).users.get_by_id(user_id)
        if user is None:
            return cls("")
        uid = user.get("id")
        obj = cls(
            name=user.get("userName"),
            password=user.get("userPassword"),
            email=user.get("email"),
            phone=user.get("phone"),
            tenant=user.get("tenantCode"),
            queue=user.get("queueName"),
            status=user.get("state"),
        )
        obj.user_id = uid
        return obj

    def update(
        self,
        password=None,
        email=None,
        phone=None,
        tenant=None,
        queue=None,
        status=None,
    ) -> None:
        """Update User."""
        client = self._get_client()
        tenant_code = tenant or self.tenant
        tenant_obj = client.tenants.get_by_code(tenant_code) if tenant_code else None
        tenant_id = tenant_obj.get("id") if tenant_obj else 0
        user = client.users.update(
            user_id=self.user_id,
            user_name=self.name,
            user_password=password or self.password,
            email=email or self.email,
            tenant_id=tenant_id,
            phone=phone if phone is not None else self.phone,
            state=status if status is not None else self.status,
        )
        self.user_id = user.get("id")
        self.name = user.get("userName")
        self.password = user.get("userPassword")
        self.email = user.get("email")
        self.phone = user.get("phone")
        self.queue = user.get("queueName")
        self.status = user.get("state")

    def delete(self) -> None:
        """Delete User."""
        self._get_client().users.delete(self.user_id)
        self.delete_all()
