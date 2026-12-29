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

"""Test API dialect resolution."""

import pytest

from pydolphinscheduler.client.dialect import V3_DIALECT, V4_DIALECT, resolve_dialect


@pytest.mark.parametrize(
    "name, expected",
    [
        (None, V4_DIALECT),
        ("auto", V4_DIALECT),
        ("AUTO", V4_DIALECT),
        ("v4", V4_DIALECT),
        ("v3", V3_DIALECT),
        ("V3", V3_DIALECT),
    ],
)
def test_resolve_dialect(name, expected):
    """Test resolving dialect names."""
    assert resolve_dialect(name) == expected


def test_resolve_dialect_invalid():
    """Test invalid dialect raises ValueError."""
    with pytest.raises(ValueError, match="Unsupported API dialect"):
        resolve_dialect("v2")
