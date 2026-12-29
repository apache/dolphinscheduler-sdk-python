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

"""DolphinScheduler Project object."""

from __future__ import annotations

from pydolphinscheduler import configuration
from pydolphinscheduler.client import DolphinClient, get_default_client
from pydolphinscheduler.models import BaseSide


class Project(BaseSide):
    """DolphinScheduler Project object."""

    def __init__(
        self,
        name: str = configuration.WORKFLOW_PROJECT,
        description: str | None = None,
        code: int | None = None,
        client: DolphinClient | None = None,
    ):
        super().__init__(name, description)
        self.code = code
        self._client = client

    def _api(self):
        return (self._client or get_default_client()).projects

    def create_if_not_exists(self, user=configuration.USER_NAME) -> None:
        """Create Project if not exists."""
        project = self._api().get_or_create(self.name, self.description)
        if isinstance(project, dict):
            self.code = project.get("code")

    @classmethod
    def get_project_by_name(
        cls,
        user=configuration.USER_NAME,
        name=None,
        client: DolphinClient | None = None,
    ) -> Project:
        """Get Project by name."""
        project = (client or get_default_client()).projects.get_by_name(name)
        if project is None:
            return cls()
        return cls(
            name=project.get("name"),
            description=project.get("description"),
            code=project.get("code"),
        )

    def update(
        self,
        user=configuration.USER_NAME,
        project_code=None,
        project_name=None,
        description=None,
    ) -> None:
        """Update Project."""
        self._api().update(project_code, project_name, description)
        self.name = project_name
        self.description = description

    def delete(self, user=configuration.USER_NAME) -> None:
        """Delete Project."""
        self._api().delete(self.code)
        self.delete_all()
