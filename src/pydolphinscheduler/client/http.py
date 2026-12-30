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

"""HTTP transport and authentication client for DolphinScheduler REST API."""

from __future__ import annotations

from collections.abc import Callable
from functools import cached_property
from logging import getLogger
from typing import Any

import httpx

from pydolphinscheduler import configuration
from pydolphinscheduler.client.dialect import (
    DS_3_1,
    DS_3_2,
    DS_3_3,
    ApiDialect,
    dialect_for_version,
    resolve_dialect,
)
from pydolphinscheduler.exceptions import (
    PyDSApiException,
    PyDSAuthException,
    PyDSNotFoundException,
)

logger = getLogger(__name__)


def _clean_mapping(mapping: dict[str, Any] | None) -> dict[str, Any] | None:
    """Drop keys with None values so form/query params match Spring @RequestParam."""
    if mapping is None:
        return None
    return {k: v for k, v in mapping.items() if v is not None}


class DolphinClient:
    """Unified HTTP client for DolphinScheduler REST API."""

    def __init__(
        self,
        url: str | None = None,
        token: str | None = None,
        username: str | None = None,
        password: str | None = None,
        timeout: int | float | None = None,
        verify_ssl: bool | None = None,
        dialect: str | None = None,
        http_client: httpx.Client | None = None,
    ):
        self.base_url = (url or configuration.API_URL).rstrip("/")
        self.token = token if token is not None else configuration.API_TOKEN
        self.username = username if username is not None else configuration.API_USERNAME
        self.password = password if password is not None else configuration.API_PASSWORD
        self.timeout = timeout if timeout is not None else configuration.API_TIMEOUT
        self.verify_ssl = verify_ssl if verify_ssl is not None else configuration.API_VERIFY_SSL
        self.dialect_mode = (dialect or configuration.API_DIALECT or "auto").strip().lower()
        self.dialect: ApiDialect = resolve_dialect(self.dialect_mode)
        self._dialect_detected: bool = self.dialect_mode not in ("auto", "")
        self._server_version: str | None = None
        self._supported_task_types: set[str] | None = None
        self._supported_task_types_loaded: bool = False

        self._http_client = http_client
        self._owns_client = http_client is None
        self._logged_in = False

    @property
    def http(self) -> httpx.Client:
        """Return lazily-initialized httpx.Client."""
        if self._http_client is None:
            self._http_client = httpx.Client(
                base_url=self.base_url,
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
        return self._http_client

    def close(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._http_client is not None and self._owns_client:
            self._http_client.close()
            self._http_client = None
            self._logged_in = False

    def __enter__(self) -> DolphinClient:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def _ensure_auth(self) -> dict[str, str]:
        """Ensure authentication headers or session cookie are ready."""
        if self.token:
            return {"token": self.token}
        if not self._logged_in:
            self._login()
        return {}

    def _login(self) -> None:
        """Authenticate via POST /login and store sessionId cookie."""
        if not self.username or not self.password:
            raise PyDSAuthException(
                "Authentication required: configure `api.token` (PYDS_API_TOKEN) "
                "or `api.username` and `api.password`.",
                status_code=401,
            )
        resp = self.http.post(
            "/login",
            data={"userName": self.username, "userPassword": self.password},
        )
        data = self._parse_response(resp)
        if isinstance(data, dict) and data.get("sessionId"):
            self.http.cookies.set("sessionId", data["sessionId"])
        self._logged_in = True

    def _parse_response(self, resp: httpx.Response) -> Any:
        """Validate HTTP status and unwrap DolphinScheduler Result envelope."""
        if resp.status_code in (401, 403):
            raise PyDSAuthException(
                f"Authentication failed ({resp.status_code}): {resp.text}",
                status_code=resp.status_code,
            )
        if resp.status_code == 404:
            raise PyDSNotFoundException(
                f"API endpoint or resource not found: {resp.request.url}",
                status_code=404,
            )
        if resp.status_code >= 400:
            try:
                err_payload = resp.json()
                msg = err_payload.get("msg") or resp.text
                code = err_payload.get("code")
            except ValueError:
                msg = resp.text
                code = None
            raise PyDSApiException(
                f"HTTP {resp.status_code}: {msg}",
                code=code,
                status_code=resp.status_code,
            )

        try:
            payload = resp.json()
        except ValueError as ex:
            raise PyDSApiException(
                f"Invalid JSON response from {resp.request.url}: {resp.text}",
                status_code=resp.status_code,
            ) from ex

        if not isinstance(payload, dict) or ("code" not in payload and "success" not in payload):
            return payload

        code = payload.get("code")
        # DS 3.2/3.3 uses int 0; DS dev (3.4+) uses string "0"
        is_ok = (code in (0, "0")) or (payload.get("success") is True)
        if is_ok:
            return payload.get("data")

        raise PyDSApiException(
            msg=payload.get("msg") or "DolphinScheduler API returned an error",
            code=code,
            status_code=resp.status_code,
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: Any | None = None,
        files: Any | None = None,
    ) -> Any:
        """Send an authenticated request to the DolphinScheduler REST API."""
        headers = self._ensure_auth()
        req_kwargs = {
            "params": _clean_mapping(params),
            "data": _clean_mapping(data),
            "json": json,
            "files": files,
            "headers": headers,
        }
        resp = self.http.request(method, path, **req_kwargs)
        if resp.status_code == 401 and not self.token:
            # Session may have expired; re-login once and retry
            self._logged_in = False
            self._login()
            resp = self.http.request(method, path, **req_kwargs)
        return self._parse_response(resp)

    @property
    def server_version(self) -> str | None:
        """Return detected DolphinScheduler server version if available."""
        return self._server_version

    def ensure_dialect(self) -> ApiDialect:
        """Detect and cache the target DolphinScheduler API dialect once."""
        if self._dialect_detected:
            return self.dialect

        try:
            product_info = self.request("GET", "/ui-plugins/query-product-info")
        except PyDSAuthException:
            raise
        except (PyDSNotFoundException, PyDSApiException):
            pass
        else:
            if isinstance(product_info, dict) and product_info.get("version"):
                self._server_version = str(product_info["version"])
                try:
                    self.dialect = dialect_for_version(self._server_version)
                except ValueError:
                    logger.warning(
                        "Unrecognized DolphinScheduler server version %r; using 3.3+ dialect.",
                        self._server_version,
                    )
                    self.dialect = DS_3_3
            else:
                self.dialect = DS_3_3
            self._dialect_detected = True
            return self.dialect

        # Fallback probe for DS <= 3.2.2 where /ui-plugins/query-product-info does not exist.
        try:
            self.request("GET", "/resources/list", params={"type": "FILE"})
            self.dialect = DS_3_1
        except PyDSAuthException:
            raise
        except PyDSApiException as exc:
            if exc.status_code == 400:
                self.dialect = DS_3_2
            else:
                logger.warning(
                    "Unexpected status %s while probing /resources/list; assuming 3.2 dialect.",
                    exc.status_code,
                )
                self.dialect = DS_3_2
        except PyDSNotFoundException:
            logger.warning("/resources/list returned 404 during dialect probe; assuming 3.2 dialect.")
            self.dialect = DS_3_2

        self._dialect_detected = True
        return self.dialect

    def get_supported_task_types(self) -> set[str] | None:
        """Query and cache supported task types from the server (DS 3.1.0+), or None if unavailable."""
        if self._supported_task_types_loaded:
            return self._supported_task_types

        try:
            items = self.request("GET", "/favourite/taskTypes")
        except PyDSAuthException:
            raise
        except (PyDSNotFoundException, PyDSApiException):
            self._supported_task_types = None
            self._supported_task_types_loaded = True
            return None

        task_types: set[str] = set()
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    # DS 3.1.x FavTaskDto uses `taskName` for task type and `taskType` for category;
                    # DS 3.2+ renamed them to `taskType` and `taskCategory`.
                    raw_type = item.get("taskName") or item.get("taskType")
                    if raw_type:
                        task_types.add(str(raw_type).strip().upper())

        self._supported_task_types = task_types or None
        self._supported_task_types_loaded = True
        return self._supported_task_types

    def request_with_dialect(
        self,
        method: str,
        path_fn: Callable[[ApiDialect], str],
        *,
        params_fn: Callable[[ApiDialect], dict[str, Any] | None] | None = None,
        data_fn: Callable[[ApiDialect], dict[str, Any] | None] | None = None,
    ) -> Any:
        """Send a request using the detected or configured API dialect."""
        dialect = self.ensure_dialect()
        return self.request(
            method,
            path_fn(dialect),
            params=params_fn(dialect) if params_fn else None,
            data=data_fn(dialect) if data_fn else None,
        )

    @cached_property
    def projects(self):
        """Project REST API."""
        from pydolphinscheduler.api.project import ProjectAPI

        return ProjectAPI(self)

    @cached_property
    def workflows(self):
        """Workflow & schedule REST API."""
        from pydolphinscheduler.api.workflow import WorkflowAPI

        return WorkflowAPI(self)

    @cached_property
    def datasources(self):
        """Datasource REST API."""
        from pydolphinscheduler.api.datasource import DatasourceAPI

        return DatasourceAPI(self)

    @cached_property
    def environments(self):
        """Environment REST API."""
        from pydolphinscheduler.api.environment import EnvironmentAPI

        return EnvironmentAPI(self)

    @cached_property
    def resources(self):
        """Resource REST API."""
        from pydolphinscheduler.api.resource import ResourceAPI

        return ResourceAPI(self)

    @cached_property
    def tenants(self):
        """Tenant REST API."""
        from pydolphinscheduler.api.tenant import TenantAPI

        return TenantAPI(self)

    @cached_property
    def users(self):
        """User REST API."""
        from pydolphinscheduler.api.user import UserAPI

        return UserAPI(self)
