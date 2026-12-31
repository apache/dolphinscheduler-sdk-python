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

"""DolphinScheduler REST client package."""

from __future__ import annotations

from pydolphinscheduler.client.dialect import (
    DS_3_1,
    DS_3_2,
    DS_3_3,
    ApiDialect,
    dialect_for_version,
    resolve_dialect,
)
from pydolphinscheduler.client.http import DolphinClient

_default_client: DolphinClient | None = None


def get_default_client() -> DolphinClient:
    """Return the shared default :class:`DolphinClient` instance."""
    global _default_client
    if _default_client is None:
        _default_client = DolphinClient()
    return _default_client


def reset_default_client() -> None:
    """Close and clear the cached default :class:`DolphinClient` instance."""
    global _default_client
    if _default_client is not None:
        _default_client.close()
        _default_client = None


__all__ = [
    "ApiDialect",
    "DS_3_1",
    "DS_3_2",
    "DS_3_3",
    "DolphinClient",
    "dialect_for_version",
    "get_default_client",
    "reset_default_client",
    "resolve_dialect",
]
