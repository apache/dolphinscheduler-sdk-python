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

"""Integration tests for DolphinClient REST API connectivity and multi-version compatibility."""

from __future__ import annotations

import os

import pytest

from pydolphinscheduler.client import DS_3_3, DolphinClient, dialect_for_version
from pydolphinscheduler.core.task import Task
from pydolphinscheduler.core.workflow import Workflow
from pydolphinscheduler.exceptions import PyDSParamException
from pydolphinscheduler.tasks.shell import Shell
from pydolphinscheduler.tasks.sub_workflow import SubWorkflow


def test_api_client_connect_and_list_projects():
    """Verify DolphinClient can authenticate via /login and list projects."""
    with DolphinClient() as client:
        projects = client.projects.list_all()
        assert isinstance(projects, list)
        user_info = client.users.get_current()
        assert user_info is not None
        assert "userName" in user_info


def test_auto_dialect_detection_matches_server():
    """Verify auto dialect detection resolves to the expected milestone dialect."""
    ds_version = os.environ.get("DS_VERSION", "dev")
    expected = dialect_for_version(ds_version)

    with DolphinClient(dialect="auto") as client:
        detected = client.ensure_dialect()
        assert detected == expected
        if expected == DS_3_3:
            assert client.server_version


def test_pre_submit_blocks_unsupported_task_type():
    """Verify Workflow.submit() blocks unsupported task types on DS 3.1+."""
    with DolphinClient(dialect="auto") as client:
        if client.get_supported_task_types() is None:
            pytest.skip("Server does not expose /favourite/taskTypes (DS < 3.1)")

        with Workflow(name="it_unsupported_task_check", client=client) as wf:
            Task(name="bad_task", task_type="NON_EXISTENT_TASK_TYPE")
            with pytest.raises(PyDSParamException, match="not supported"):
                wf.submit()


def test_sub_workflow_submit_across_dialects():
    """Verify SubWorkflow submits cleanly across DS 3.0-3.4+/dev dialects."""
    child_name = "it_sub_workflow_child"
    parent_name = "it_sub_workflow_parent"

    with DolphinClient(dialect="auto") as client:
        with Workflow(name=child_name, client=client) as child_wf:
            Shell(name="child_shell", command="echo child")
            child_wf.submit()

        with Workflow(name=parent_name, client=client) as parent_wf:
            SubWorkflow(name="call_child", workflow_name=child_name)
            code = parent_wf.submit()
            assert code is not None
