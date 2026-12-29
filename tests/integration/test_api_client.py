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

"""Integration tests for DolphinClient REST API connectivity."""

from pydolphinscheduler.client import DolphinClient


def test_api_client_connect_and_list_projects():
    """Verify DolphinClient can authenticate via /login and list projects."""
    with DolphinClient() as client:
        projects = client.projects.list_all()
        assert isinstance(projects, list)
        user_info = client.users.get_current()
        assert user_info is not None
        assert "userName" in user_info
