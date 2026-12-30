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

"""Test models, core workflow, task, resource, and engine integration with DolphinClient."""

import httpx
import pytest
import respx

from pydolphinscheduler.client import DolphinClient
from pydolphinscheduler.core.resource import Resource
from pydolphinscheduler.core.workflow import Workflow
from pydolphinscheduler.exceptions import PyDSParamException
from pydolphinscheduler.models import Project, Tenant, User
from pydolphinscheduler.models.datasource import Datasource
from pydolphinscheduler.tasks.shell import Shell

BASE_URL = "http://127.0.0.1:12345/dolphinscheduler"


def _ok(data=None):
    return httpx.Response(200, json={"code": "0", "msg": "success", "data": data})


@respx.mock
def test_workflow_submit_does_not_create_user_or_tenant():
    """Verify Workflow.submit() no longer calls /users or /tenants endpoints."""
    users_route = respx.post(f"{BASE_URL}/users/create").mock(return_value=_ok())
    tenants_route = respx.post(f"{BASE_URL}/tenants").mock(return_value=_ok())

    respx.get(f"{BASE_URL}/projects").mock(return_value=_ok({"totalList": [{"code": 10, "name": "proj"}]}))
    respx.get(f"{BASE_URL}/projects/10/workflow-definition/query-by-name").mock(
        side_effect=[
            httpx.Response(200, json={"code": "10001", "msg": "not exist"}),
            httpx.Response(200, json={"code": "10001", "msg": "not exist"}),
            _ok({"workflowDefinition": {"id": 1, "code": 2001, "name": "my_wf"}}),
        ]
    )
    respx.get(f"{BASE_URL}/projects/10/task-definition/gen-task-codes").mock(return_value=_ok([1001]))
    respx.get(f"{BASE_URL}/favourite/taskTypes").mock(return_value=_ok([{"taskType": "SHELL"}]))
    respx.post(f"{BASE_URL}/projects/10/workflow-definition").mock(return_value=_ok({"code": 2001}))
    respx.post(f"{BASE_URL}/projects/10/workflow-definition/2001/release").mock(return_value=_ok(True))
    respx.post(f"{BASE_URL}/projects/10/executors/start-workflow-instance").mock(return_value=_ok([888]))

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        with Workflow(name="my_wf", project="proj", client=client) as wf:
            Shell(name="s1", command="echo hi")
            code = wf.submit()
            assert code == 2001
            assert wf.start() == [888]

    assert not users_route.called
    assert not tenants_route.called


@respx.mock
def test_workflow_submit_blocks_unsupported_task_type():
    """Verify Workflow.submit() blocks unsupported task types before any write calls."""
    respx.get(f"{BASE_URL}/projects").mock(return_value=_ok({"totalList": [{"code": 10, "name": "proj"}]}))
    respx.get(f"{BASE_URL}/projects/10/process-definition/query-by-name").mock(
        return_value=httpx.Response(200, json={"code": 0, "msg": "not exist"})
    )
    respx.get(f"{BASE_URL}/projects/10/task-definition/gen-task-codes").mock(return_value=_ok([1001]))
    respx.get(f"{BASE_URL}/favourite/taskTypes").mock(return_value=_ok([{"taskName": "PYTHON"}]))
    create_wf_route = respx.post(f"{BASE_URL}/projects/10/process-definition").mock(
        return_value=_ok({"code": 2001})
    )

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.1") as client:
        with Workflow(name="blocked_wf", project="proj", client=client) as wf:
            Shell(name="s1", command="echo hi")
            with pytest.raises(PyDSParamException, match="not supported"):
                wf.submit()

    assert not create_wf_route.called


@respx.mock
def test_models_crud_and_resource_with_client():
    """Test Project, Tenant, User, Datasource, and Resource against REST client."""
    respx.get(f"{BASE_URL}/datasources").mock(
        return_value=_ok(
            {
                "totalList": [
                    {
                        "id": 7,
                        "name": "mysql-ds",
                        "type": "MYSQL",
                        "userId": 1,
                        "connectionParams": '{"jdbcUrl":"jdbc:mysql://127.0.0.1:3306/db","database":"db","user":"u","password":"p"}',
                    }
                ]
            }
        )
    )
    respx.get(f"{BASE_URL}/resources/list").mock(
        return_value=_ok([{"name": "test.sh", "fullName": "/test.sh"}])
    )
    respx.put(f"{BASE_URL}/resources/update-content").mock(return_value=_ok())

    respx.get(f"{BASE_URL}/projects").mock(
        return_value=_ok({"totalList": [{"code": 10, "name": "p1", "description": "d"}]})
    )
    respx.put(f"{BASE_URL}/projects/10").mock(return_value=_ok(True))
    respx.delete(f"{BASE_URL}/projects/10").mock(return_value=_ok(True))

    respx.get(f"{BASE_URL}/tenants/list").mock(
        return_value=_ok([{"id": 2, "tenantCode": "t1", "description": "d"}])
    )
    respx.put(f"{BASE_URL}/tenants/2").mock(return_value=_ok(True))
    respx.delete(f"{BASE_URL}/tenants/2").mock(return_value=_ok(True))

    respx.get(f"{BASE_URL}/users/list-paging").mock(
        return_value=_ok({"totalList": [{"id": 5, "userName": "u1", "email": "a@b.c", "state": 1}]})
    )
    respx.post(f"{BASE_URL}/users/update").mock(
        return_value=_ok({"id": 5, "userName": "u1", "email": "a@b.c", "state": 1})
    )
    respx.post(f"{BASE_URL}/users/delete").mock(return_value=_ok())

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        ds = Datasource.get("mysql-ds", "MYSQL", client=client)
        assert ds.id == 7
        assert ds.type == "MYSQL"
        assert ds.type_code == 0

        res = Resource(name="/test.sh", content="echo 1")
        assert res.get_fullname_from_database(client=client) == "/test.sh"
        res.create_or_update_resource(client=client)

        proj = Project.get_project_by_name(name="p1", client=client)
        assert proj.code == 10
        proj._client = client
        proj.update(project_code=10, project_name="p1-new", description="d2")
        proj.delete()

        ten = Tenant.get_tenant("t1", client=client)
        assert ten.tenant_id == 2
        ten._client = client
        ten.update(code="t1", description="d2")
        ten.delete()

        usr = User.get_user(5, client=client)
        assert usr.user_id == 5
        usr._client = client
        usr.update(email="new@b.c")
        usr.delete()
