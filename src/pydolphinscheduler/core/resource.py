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

"""Module resource."""

from __future__ import annotations

from pydolphinscheduler.client import DolphinClient, get_default_client
from pydolphinscheduler.exceptions import PyDSParamException
from pydolphinscheduler.models import Base


class Resource(Base):
    """resource object, will define the resources that you want to create or update.

    :param name: The fullname of resource.Includes path and suffix.
    :param content: The description of resource.
    :param description: The description of resource.
    :param user_name: The user name of resource.
    """

    _DEFINE_ATTR = {"name", "content", "description", "user_name"}

    def __init__(
        self,
        name: str,
        content: str | None = None,
        description: str | None = None,
        user_name: str | None = None,
    ):
        super().__init__(name, description)
        self.content = content
        self.user_name = user_name
        self._resource_code = None

    def get_info_from_database(self, client: DolphinClient | None = None):
        """Get resource info from DolphinScheduler REST API."""
        return (client or get_default_client()).resources.get_file_info(self.name)

    def get_fullname_from_database(self, client: DolphinClient | None = None):
        """Get resource fullname from DolphinScheduler REST API."""
        info = self.get_info_from_database(client=client)
        return info.get("fullName") if isinstance(info, dict) else None

    def create_or_update_resource(self, client: DolphinClient | None = None):
        """Create or update resource via DolphinScheduler REST API."""
        if not self.content:
            raise PyDSParamException(
                "`content` is required when create or update resource."
            )
        return (client or get_default_client()).resources.create_or_update(
            self.name,
            self.content,
        )
