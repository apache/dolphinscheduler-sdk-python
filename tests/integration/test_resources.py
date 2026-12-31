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

"""Test pydolphinscheduler resources."""

import pytest

from pydolphinscheduler.core.resource import Resource
from pydolphinscheduler.exceptions import PyDSApiException
from pydolphinscheduler.models.user import User
from tests.testing.constants import UNIT_TEST_TENANT, UNIT_TEST_USER_NAME

name = "unittest_resource.txt"
content = "unittest_resource_content"
_storage_disabled = False


@pytest.fixture(scope="module")
def tmp_user():
    """Get a temporary user."""
    user = User(
        name=UNIT_TEST_USER_NAME,
        password="unittest-password",
        email="test-email@abc.com",
        phone="17366637777",
        tenant=UNIT_TEST_TENANT,
        queue="test-queue",
        status=1,
    )
    user.create_if_not_exists()
    yield
    user.delete()


def test_create_or_update(tmp_user):
    """Test create or update resource via REST API."""
    global _storage_disabled
    resource = Resource(name=name, content=content, user_name=UNIT_TEST_USER_NAME)
    try:
        resource.create_or_update_resource()
    except PyDSApiException as exc:
        if "storage not startup" in str(exc).lower():
            _storage_disabled = True
            pytest.skip("Resource storage is not enabled on this DolphinScheduler standalone image")
        raise
    result = resource.get_info_from_database()
    assert result is not None and isinstance(result, dict)
    assert result.get("name") == name


def test_get_resource_info(tmp_user):
    """Test get resource info via REST API."""
    if _storage_disabled:
        pytest.skip("Resource storage is not enabled on this DolphinScheduler standalone image")
    resource = Resource(name=name, user_name=UNIT_TEST_USER_NAME)
    result = resource.get_info_from_database()
    assert result is not None and isinstance(result, dict)
    assert result.get("name") == name
