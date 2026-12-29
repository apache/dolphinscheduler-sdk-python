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

"""User REST API wrapper."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pydolphinscheduler.client.http import DolphinClient


class UserAPI:
    """REST API operations for DolphinScheduler users."""

    def __init__(self, client: DolphinClient):
        self.client = client

    def get_current(self) -> dict[str, Any]:
        """Get the currently authenticated user's profile."""
        return self.client.request("GET", "/users/get-user-info")

    def create(
        self,
        user_name: str,
        user_password: str,
        email: str,
        tenant_id: int,
        phone: str | None = None,
        state: int = 1,
    ) -> dict[str, Any]:
        """Create a user."""
        return self.client.request(
            "POST",
            "/users/create",
            data={
                "userName": user_name,
                "userPassword": user_password,
                "email": email,
                "tenantId": tenant_id,
                "phone": phone or "",
                "state": state,
            },
        )

    def list_paging(
        self,
        search_val: str | None = None,
        page_no: int = 1,
        page_size: int = 100,
    ) -> dict[str, Any]:
        """Query users with pagination."""
        return self.client.request(
            "GET",
            "/users/list-paging",
            params={
                "searchVal": search_val,
                "pageNo": page_no,
                "pageSize": page_size,
            },
        )

    def get_by_id(self, user_id: int) -> dict[str, Any] | None:
        """Find a user by ID."""
        page = self.list_paging(page_no=1, page_size=100)
        items = page.get("totalList", []) if isinstance(page, dict) else (page or [])
        for user in items:
            if user.get("id") == user_id:
                return user
        return None

    def update(
        self,
        user_id: int,
        user_name: str,
        user_password: str,
        email: str,
        tenant_id: int,
        phone: str | None = None,
        state: int = 1,
        time_zone: str | None = None,
    ) -> dict[str, Any]:
        """Update an existing user."""
        return self.client.request(
            "POST",
            "/users/update",
            data={
                "id": user_id,
                "userName": user_name,
                "userPassword": user_password,
                "email": email,
                "tenantId": tenant_id,
                "phone": phone or "",
                "state": state,
                "timeZone": time_zone,
            },
        )

    def delete(self, user_id: int) -> Any:
        """Delete a user by ID."""
        return self.client.request(
            "POST",
            "/users/delete",
            data={"id": user_id},
        )
