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

"""Test domain REST API resource wrappers."""

import httpx
import pytest
import respx

from pydolphinscheduler.client import DolphinClient
from pydolphinscheduler.exceptions import PyDSNotFoundException, PyDSParamException

BASE_URL = "http://127.0.0.1:12345/dolphinscheduler"


def _ok(data=None):
    return httpx.Response(200, json={"code": "0", "msg": "success", "data": data})


@respx.mock
def test_project_api():
    """Test ProjectAPI CRUD."""
    respx.get(f"{BASE_URL}/projects").mock(
        side_effect=[
            _ok({"totalList": []}),
            _ok({"totalList": [{"code": 10, "name": "proj-a"}]}),
        ]
    )
    respx.post(f"{BASE_URL}/projects").mock(return_value=_ok({"code": 10, "name": "proj-a"}))
    respx.put(f"{BASE_URL}/projects/10/resource-authorizations/WORKER_GROUP").mock(return_value=_ok())
    respx.put(f"{BASE_URL}/projects/10/resource-authorizations/TENANT").mock(return_value=_ok())
    respx.get(f"{BASE_URL}/projects/list").mock(return_value=_ok([{"code": 10, "name": "proj-a"}]))
    respx.put(f"{BASE_URL}/projects/10").mock(return_value=_ok(True))
    respx.delete(f"{BASE_URL}/projects/10").mock(return_value=_ok(True))

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        assert client.projects.get_or_create("proj-a")["code"] == 10
        assert client.projects.get_or_create("proj-a")["code"] == 10
        assert len(client.projects.list_all()) == 1
        assert client.projects.update(10, "proj-a", "desc") is True
        assert client.projects.delete(10) is True


@respx.mock
def test_datasource_and_environment_api():
    """Test DatasourceAPI and EnvironmentAPI."""
    respx.get(f"{BASE_URL}/datasources").mock(
        side_effect=[
            _ok({"totalList": [{"id": 1, "name": "ds1", "type": "MYSQL"}]}),
            _ok({"totalList": []}),
            _ok(
                {
                    "totalList": [
                        {"id": 1, "name": "dup", "type": "MYSQL"},
                        {"id": 2, "name": "dup", "type": "MYSQL"},
                    ]
                }
            ),
        ]
    )
    respx.get(f"{BASE_URL}/environment/query-environment-list").mock(
        return_value=_ok([{"code": 999, "name": "env1"}])
    )

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        assert client.datasources.get_by_name("ds1", "mysql")["id"] == 1
        with pytest.raises(PyDSNotFoundException):
            client.datasources.get_by_name("missing")
        with pytest.raises(PyDSParamException):
            client.datasources.get_by_name("dup")

        assert client.environments.get_code_by_name("env1") == 999
        with pytest.raises(PyDSNotFoundException):
            client.environments.get_code_by_name("missing-env")


@respx.mock
def test_resource_api():
    """Test ResourceAPI list, get, create, and update."""
    respx.get(f"{BASE_URL}/resources/list").mock(
        side_effect=[
            _ok([{"name": "dir", "children": [{"name": "a.py", "fullName": "/a.py"}]}]),
            _ok([]),
            _ok([{"name": "b.py", "fullName": "/sub/b.py"}]),
            _ok([]),
        ]
    )
    respx.post(f"{BASE_URL}/resources/online-create").mock(return_value=_ok())
    respx.put(f"{BASE_URL}/resources/update-content").mock(return_value=_ok())

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        info = client.resources.get_file_info("/a.py")
        assert info["fullName"] == "/a.py"
        client.resources.create_or_update("/sub/b.py", "print(1)")
        client.resources.create_or_update("/sub/b.py", "print(2)")
        with pytest.raises(PyDSNotFoundException):
            client.resources.get_file_info("/missing.py")


@respx.mock
def test_tenant_and_user_api():
    """Test TenantAPI and UserAPI."""
    respx.post(f"{BASE_URL}/tenants").mock(return_value=_ok({"id": 2, "tenantCode": "t1"}))
    respx.get(f"{BASE_URL}/tenants/list").mock(return_value=_ok([{"id": 2, "tenantCode": "t1"}]))
    respx.put(f"{BASE_URL}/tenants/2").mock(return_value=_ok(True))
    respx.delete(f"{BASE_URL}/tenants/2").mock(return_value=_ok(True))

    respx.get(f"{BASE_URL}/users/get-user-info").mock(return_value=_ok({"id": 1, "userName": "admin"}))
    respx.post(f"{BASE_URL}/users/create").mock(return_value=_ok({"id": 5, "userName": "u1"}))
    respx.get(f"{BASE_URL}/users/list-paging").mock(
        return_value=_ok({"totalList": [{"id": 5, "userName": "u1"}]})
    )
    respx.post(f"{BASE_URL}/users/update").mock(return_value=_ok({"id": 5, "userName": "u1"}))
    respx.post(f"{BASE_URL}/users/delete").mock(return_value=_ok())

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        assert client.tenants.create("t1")["id"] == 2
        assert client.tenants.get_by_code("t1")["id"] == 2
        assert client.tenants.get_by_code("missing") is None
        assert client.tenants.update(2, "t1") is True
        assert client.tenants.delete(2) is True

        assert client.users.get_current()["userName"] == "admin"
        assert client.users.create("u1", "pwd", "a@b.c", 2)["id"] == 5
        assert client.users.get_by_id(5)["userName"] == "u1"
        assert client.users.get_by_id(999) is None
        assert client.users.update(5, "u1", "pwd", "a@b.c", 2)["id"] == 5
        client.users.delete(5)


@respx.mock
def test_workflow_api_create_update_schedule_and_exec():
    """Test WorkflowAPI full lifecycle."""
    respx.get(f"{BASE_URL}/projects").mock(return_value=_ok({"totalList": [{"code": 10, "name": "proj"}]}))
    respx.get(f"{BASE_URL}/users/get-user-info").mock(return_value=_ok({"id": 1, "tenantId": 0}))
    respx.get(f"{BASE_URL}/tenants/list").mock(return_value=_ok([{"id": 2, "tenantCode": "t1"}]))
    respx.get(f"{BASE_URL}/projects/10/task-definition/gen-task-codes").mock(return_value=_ok([1001]))
    # 1) get_code_and_version (workflow not exist), 2) create, 3) update, 4) exec, 5) info, 6) dep
    respx.get(f"{BASE_URL}/projects/10/workflow-definition/query-by-name").mock(
        side_effect=[
            httpx.Response(200, json={"code": "10001", "msg": "not exist"}),
            httpx.Response(200, json={"code": "10001", "msg": "not exist"}),
            _ok(
                {
                    "workflowDefinition": {
                        "id": 1,
                        "code": 2001,
                        "name": "wf",
                        "releaseState": "ONLINE",
                    },
                    "taskDefinitionList": [{"name": "t1", "code": 1001, "version": 1}],
                }
            ),
            _ok(
                {
                    "workflowDefinition": {
                        "id": 1,
                        "code": 2001,
                        "name": "wf",
                        "releaseState": "ONLINE",
                    },
                    "taskDefinitionList": [{"name": "t1", "code": 1001, "version": 1}],
                }
            ),
            _ok(
                {
                    "workflowDefinition": {
                        "id": 1,
                        "code": 2001,
                        "name": "wf",
                        "releaseState": "ONLINE",
                    },
                    "taskDefinitionList": [{"name": "t1", "code": 1001, "version": 1}],
                }
            ),
            _ok(
                {
                    "workflowDefinition": {
                        "id": 1,
                        "code": 2001,
                        "name": "wf",
                        "releaseState": "ONLINE",
                    },
                    "taskDefinitionList": [{"name": "t1", "code": 1001, "version": 1}],
                }
            ),
        ]
    )
    respx.post(f"{BASE_URL}/projects/10/workflow-definition").mock(return_value=_ok({"code": 2001}))
    respx.put(f"{BASE_URL}/projects/10/workflow-definition/2001").mock(return_value=_ok({"code": 2001}))
    respx.post(f"{BASE_URL}/projects/10/workflow-definition/2001/release").mock(return_value=_ok(True))
    respx.get(f"{BASE_URL}/projects/10/schedules").mock(
        side_effect=[
            _ok({"totalList": []}),
            _ok({"totalList": [{"id": 55}]}),
        ]
    )
    respx.post(f"{BASE_URL}/projects/10/schedules").mock(return_value=_ok({"id": 55}))
    respx.put(f"{BASE_URL}/projects/10/schedules/55").mock(return_value=_ok({"id": 55}))
    respx.post(f"{BASE_URL}/projects/10/schedules/55/online").mock(return_value=_ok(True))
    respx.post(f"{BASE_URL}/projects/10/executors/start-workflow-instance").mock(return_value=_ok([777]))

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.3") as client:
        assert client.workflows.get_code_and_version("proj", "wf", "t1") == {
            "code": 1001,
            "version": 0,
        }
        code = client.workflows.create_or_update_workflow(
            project_name="proj",
            name="wf",
            description="d",
            global_params="[]",
            warning_type="NONE",
            warning_group_id=0,
            execution_type="PARALLEL",
            timeout=0,
            worker_group="default",
            release_state="online",
            task_relation_json="[]",
            task_definition_json="[]",
            schedule='{"crontab":"0 0 * * * ? *"}',
            online_schedule=True,
        )
        assert code == 2001
        code2 = client.workflows.create_or_update_workflow(
            project_name="proj",
            name="wf",
            description="d",
            global_params="[]",
            warning_type="NONE",
            warning_group_id=0,
            execution_type="PARALLEL",
            timeout=0,
            worker_group="default",
            release_state=0,
            task_relation_json="[]",
            task_definition_json="[]",
            schedule='{"crontab":"0 0 * * * ? *"}',
            online_schedule=False,
        )
        assert code2 == 2001
        assert client.workflows.exec_workflow_instance("proj", "wf") == [777]
        assert client.workflows.get_workflow_info("proj", "wf")["code"] == 2001
        dep = client.workflows.get_dependent_info("proj", "wf", "t1")
        assert dep == {
            "projectCode": 10,
            "workflowDefinitionCode": 2001,
            "taskDefinitionCode": 1001,
        }


@respx.mock
def test_workflow_api_ds_3_1_sends_tenant_code():
    """Test DS <= 3.1 dialect sends required tenantCode on workflow create/update."""
    respx.get(f"{BASE_URL}/projects").mock(return_value=_ok({"totalList": [{"code": 10, "name": "proj"}]}))
    respx.get(f"{BASE_URL}/users/get-user-info").mock(return_value=_ok({"id": 1, "tenantId": 0}))
    respx.get(f"{BASE_URL}/tenants/list").mock(return_value=_ok([{"id": 2, "tenantCode": "t1"}]))
    respx.get(f"{BASE_URL}/projects/10/process-definition/query-by-name").mock(
        side_effect=[
            httpx.Response(200, json={"code": 10001, "msg": "not exist"}),
            _ok({"processDefinition": {"id": 1, "code": 2001, "name": "wf", "releaseState": "ONLINE"}}),
        ]
    )
    respx.get(f"{BASE_URL}/projects/10/process-definition").mock(return_value=_ok({"totalList": []}))
    post_route = respx.post(f"{BASE_URL}/projects/10/process-definition").mock(
        return_value=_ok({"code": 2001})
    )
    put_route = respx.put(f"{BASE_URL}/projects/10/process-definition/2001").mock(
        return_value=_ok({"code": 2001})
    )
    respx.post(f"{BASE_URL}/projects/10/process-definition/2001/release").mock(return_value=_ok(True))

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.1.9") as client:
        client.workflows.create_or_update_workflow(
            project_name="proj",
            name="wf",
            description="d",
            global_params="[]",
            warning_type="NONE",
            warning_group_id=0,
            execution_type="PARALLEL",
            timeout=0,
            worker_group="default",
            release_state="online",
            task_relation_json="[]",
            task_definition_json="[]",
            tenant_code="t1",
        )
        client.workflows.create_or_update_workflow(
            project_name="proj",
            name="wf",
            description="d",
            global_params="[]",
            warning_type="NONE",
            warning_group_id=0,
            execution_type="PARALLEL",
            timeout=0,
            worker_group="default",
            release_state="online",
            task_relation_json="[]",
            task_definition_json="[]",
            tenant_code="t1",
        )
    assert "tenantCode=t1" in post_route.calls[0].request.content.decode()
    assert "tenantCode=t1" in put_route.calls[0].request.content.decode()


@respx.mock
def test_resource_api_ds_3_1_compat():
    """Test ResourceAPI compatibility on DS 3.1 (pid & /{id}/update-content)."""
    respx.get(f"{BASE_URL}/resources/list").mock(
        side_effect=[
            _ok([]),  # get_file_info("/root.sh") -> not found
            _ok([]),  # get_file_info("/sub/nested.sh") -> not found
            _ok([{"id": 42, "name": "sub", "fullName": "/sub", "children": []}]),  # _resolve_parent_pid
            _ok([{"id": 99, "name": "root.sh", "fullName": "/root.sh"}]),  # get_file_info for update
        ]
    )
    post_31 = respx.post(f"{BASE_URL}/resources/online-create").mock(return_value=_ok())
    put_31 = respx.put(f"{BASE_URL}/resources/99/update-content").mock(return_value=_ok())

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.1") as client:
        client.resources.create_or_update("/root.sh", "echo root")
        client.resources.create_or_update("/sub/nested.sh", "echo sub")
        client.resources.create_or_update("/root.sh", "echo updated")

    assert "pid=-1" in post_31.calls[0].request.content.decode()
    assert "pid=42" in post_31.calls[1].request.content.decode()
    assert put_31.called


@respx.mock
def test_resource_api_ds_3_2_compat():
    """Test ResourceAPI compatibility on DS 3.2 (fullName & tenantCode)."""
    list_32 = respx.get(f"{BASE_URL}/resources/list").mock(
        return_value=_ok([{"id": 12, "name": "a.py", "fullName": "/a.py"}])
    )
    put_32 = respx.put(f"{BASE_URL}/resources/update-content").mock(return_value=_ok())

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.2") as client:
        client.resources.create_or_update("/a.py", "print(2)", tenant_code="my_tenant")

    assert list_32.calls[0].request.url.params["fullName"] == ""
    body_32 = put_32.calls[0].request.content.decode()
    assert "tenantCode=my_tenant" in body_32
    assert "fullName=%2Fa.py" in body_32


@respx.mock
def test_project_and_tenant_compat_for_3_0():
    """Test ProjectAPI.create ignores SPA HTML 200, and update APIs send userName/queueId."""
    respx.post(f"{BASE_URL}/projects").mock(return_value=_ok({"code": 10, "name": "p"}))
    respx.put(f"{BASE_URL}/projects/10/resource-authorizations/WORKER_GROUP").mock(
        return_value=httpx.Response(200, text="<!doctype html><html></html>")
    )
    respx.put(f"{BASE_URL}/projects/10/resource-authorizations/TENANT").mock(
        return_value=httpx.Response(200, text="<!doctype html><html></html>")
    )
    proj_put = respx.put(f"{BASE_URL}/projects/10").mock(return_value=_ok(True))
    ten_put = respx.put(f"{BASE_URL}/tenants/2").mock(return_value=_ok(True))

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.0.6") as client:
        assert client.projects.create("p")["code"] == 10
        assert client.projects.update(10, "p", "desc") is True
        assert client.tenants.update(2, "t1", "desc") is True

    assert "userName=admin" in proj_put.calls[0].request.content.decode()
    assert "queueId=1" in ten_put.calls[0].request.content.decode()


@respx.mock
def test_workflow_get_by_name_falls_back_to_paging_on_api_error():
    """Test WorkflowAPI.get_by_name falls back to paging + get_by_code if query-by-name errors."""
    respx.get(f"{BASE_URL}/projects/10/process-definition/query-by-name").mock(
        return_value=httpx.Response(200, json={"code": 50003, "msg": "process definition wf does not exist"})
    )
    respx.get(f"{BASE_URL}/projects/10/process-definition").mock(
        return_value=_ok({"totalList": [{"code": 2001, "name": "wf"}]})
    )
    respx.get(f"{BASE_URL}/projects/10/process-definition/2001").mock(
        return_value=_ok({"processDefinition": {"code": 2001, "name": "wf"}})
    )

    with DolphinClient(url=BASE_URL, token="tok", dialect="3.1.9") as client:
        res = client.workflows.get_by_name(10, "wf")
        assert res["processDefinition"]["code"] == 2001
