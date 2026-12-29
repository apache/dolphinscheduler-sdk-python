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

"""Test DolphinClient HTTP transport, authentication, and Result unwrapping."""

import httpx
import pytest
import respx

from pydolphinscheduler.client import (
    V3_DIALECT,
    DolphinClient,
    get_default_client,
    reset_default_client,
)
from pydolphinscheduler.exceptions import (
    PyDSApiException,
    PyDSAuthException,
    PyDSNotFoundException,
)

BASE_URL = "http://127.0.0.1:12345/dolphinscheduler"


@pytest.mark.parametrize("code_val", [0, "0"])
@respx.mock
def test_token_auth_and_result_codes(code_val):
    """Test token header and both int 0 (3.x) and str '0' (dev) success codes."""
    route = respx.get(f"{BASE_URL}/projects/list").mock(
        return_value=httpx.Response(
            200,
            json={
                "code": code_val,
                "msg": "success",
                "data": [{"code": 1, "name": "p"}],
            },
        )
    )
    with DolphinClient(url=BASE_URL, token="my-secret-token") as client:
        data = client.request("GET", "/projects/list")
        assert data == [{"code": 1, "name": "p"}]
        assert route.called
        assert route.calls[0].request.headers["token"] == "my-secret-token"


@respx.mock
def test_username_password_login_and_401_retry():
    """Test session login and automatic re-login on 401."""
    login_route = respx.post(f"{BASE_URL}/login").mock(
        return_value=httpx.Response(
            200,
            json={"code": "0", "msg": "success", "data": {"sessionId": "sess-123"}},
        )
    )
    projects_route = respx.get(f"{BASE_URL}/projects/list").mock(
        side_effect=[
            httpx.Response(401, text="expired"),
            httpx.Response(200, json={"code": "0", "msg": "success", "data": []}),
        ]
    )
    with DolphinClient(
        url=BASE_URL, token="", username="admin", password="pwd"
    ) as client:
        res = client.request("GET", "/projects/list")
        assert res == []
        assert login_route.call_count == 2
        assert projects_route.call_count == 2


def test_missing_credentials_raises_auth_error():
    """Test missing token and username/password raises PyDSAuthException."""
    with DolphinClient(
        url=BASE_URL, token="", username="", password=""
    ) as client, pytest.raises(PyDSAuthException):
        client.request("GET", "/projects/list")


@respx.mock
def test_error_status_mapping():
    """Test HTTP and business error mapping."""
    respx.get(f"{BASE_URL}/auth-err").mock(
        return_value=httpx.Response(403, text="forbidden")
    )
    respx.get(f"{BASE_URL}/not-found").mock(
        return_value=httpx.Response(404, text="not found")
    )
    respx.get(f"{BASE_URL}/server-err").mock(
        return_value=httpx.Response(500, json={"code": "10001", "msg": "boom"})
    )
    respx.get(f"{BASE_URL}/biz-err").mock(
        return_value=httpx.Response(200, json={"code": "50001", "msg": "bad param"})
    )
    respx.get(f"{BASE_URL}/bad-json").mock(
        return_value=httpx.Response(200, text="not-json")
    )

    with DolphinClient(url=BASE_URL, token="tok") as client:
        with pytest.raises(PyDSAuthException):
            client.request("GET", "/auth-err")
        with pytest.raises(PyDSNotFoundException):
            client.request("GET", "/not-found")
        with pytest.raises(PyDSApiException, match="boom"):
            client.request("GET", "/server-err")
        with pytest.raises(PyDSApiException, match="bad param"):
            client.request("GET", "/biz-err")
        with pytest.raises(PyDSApiException, match="Invalid JSON"):
            client.request("GET", "/bad-json")


@respx.mock
def test_auto_dialect_fallback_to_v3():
    """Test auto dialect falls back from v4 to v3 when v4 endpoint returns 404."""
    v4_route = respx.get(
        f"{BASE_URL}/projects/100/workflow-definition/query-by-name"
    ).mock(return_value=httpx.Response(404, text="not found"))
    v3_route = respx.get(
        f"{BASE_URL}/projects/100/process-definition/query-by-name"
    ).mock(
        return_value=httpx.Response(
            200,
            json={
                "code": 0,
                "msg": "success",
                "data": {"processDefinition": {"code": 9}},
            },
        )
    )

    with DolphinClient(url=BASE_URL, token="tok", dialect="auto") as client:
        res = client.request_with_dialect(
            "GET",
            lambda d: f"/projects/100/{d.workflow_definition_path}/query-by-name",
            params_fn=lambda _d: {"name": "wf"},
        )
        assert v4_route.called
        assert v3_route.called
        assert client.dialect == V3_DIALECT
        assert res["processDefinition"]["code"] == 9


def test_default_client_singleton_and_reset():
    """Test get_default_client and reset_default_client lifecycle."""
    reset_default_client()
    c1 = get_default_client()
    c2 = get_default_client()
    assert c1 is c2
    reset_default_client()
    c3 = get_default_client()
    assert c3 is not c1
    reset_default_client()
