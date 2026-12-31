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

"""Test API dialect resolution and version parsing."""

import pytest

from pydolphinscheduler.client.dialect import (
    DS_3_1,
    DS_3_2,
    DS_3_3,
    dialect_for_version,
    parse_ds_version,
    resolve_dialect,
)


@pytest.mark.parametrize(
    "version, expected",
    [
        ("2.0.0", (2, 0)),
        ("v2.0.9", (2, 0)),
        ("3.0.6", (3, 0)),
        ("3.1", (3, 1)),
        ("3.1.9", (3, 1)),
        ("3.2.2", (3, 2)),
        ("3.3.0-alpha", (3, 3)),
        ("3.4.3", (3, 4)),
        ("dev", (99, 0)),
        ("LATEST", (99, 0)),
        ("snapshot", (99, 0)),
        ("auto", None),
        ("invalid", None),
    ],
)
def test_parse_ds_version(version, expected):
    """Test parsing DolphinScheduler version strings."""
    assert parse_ds_version(version) == expected


@pytest.mark.parametrize(
    "version, expected",
    [
        ("2.0.0", DS_3_1),
        ("2.0.9", DS_3_1),
        ("3.0.0", DS_3_1),
        ("3.0.6", DS_3_1),
        ("3.1", DS_3_1),
        ("3.1.9", DS_3_1),
        ("3.2", DS_3_2),
        ("3.2.2", DS_3_2),
        ("3.3", DS_3_3),
        ("3.3.0-alpha", DS_3_3),
        ("3.3.1", DS_3_3),
        ("3.4.0", DS_3_3),
        ("3.4.3", DS_3_3),
        ("dev", DS_3_3),
        ("latest", DS_3_3),
    ],
)
def test_dialect_for_version(version, expected):
    """Test mapping DolphinScheduler version strings to milestone dialects."""
    assert dialect_for_version(version) == expected


@pytest.mark.parametrize(
    "name, expected",
    [
        (None, DS_3_3),
        ("", DS_3_3),
        ("auto", DS_3_3),
        ("AUTO", DS_3_3),
        ("2.0.9", DS_3_1),
        ("3.1", DS_3_1),
        ("3.2", DS_3_2),
        ("3.3", DS_3_3),
        ("3.4.3", DS_3_3),
    ],
)
def test_resolve_dialect(name, expected):
    """Test resolving dialect names and versions."""
    assert resolve_dialect(name) == expected


@pytest.mark.parametrize("bad_version", ["1.3.9", "1.2.0", "v1.0.0", "unknown", "v3"])
def test_resolve_dialect_invalid(bad_version):
    """Test unsupported or <2.0 versions raise ValueError."""
    with pytest.raises(ValueError, match="Unsupported"):
        resolve_dialect(bad_version)


def test_dialect_attributes():
    """Verify key protocol attributes across all 3 milestone dialects."""
    assert DS_3_1.workflow_requires_tenant is True
    assert DS_3_1.resource_api_style == "pid"
    assert DS_3_1.sub_workflow_task_type == "SUB_PROCESS"
    assert DS_3_1.sub_workflow_code_param == "processDefinitionCode"

    assert DS_3_2.workflow_requires_tenant is False
    assert DS_3_2.resource_api_style == "full_name_tenant"
    assert DS_3_2.sub_workflow_task_type == "SUB_PROCESS"

    assert DS_3_3.workflow_requires_tenant is False
    assert DS_3_3.resource_api_style == "full_name"
    assert DS_3_3.sub_workflow_task_type == "SUB_WORKFLOW"
    assert DS_3_3.sub_workflow_code_param == "workflowDefinitionCode"
