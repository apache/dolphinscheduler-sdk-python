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

"""Exceptions for pydolphinscheduler."""

from __future__ import annotations


class PyDSBaseException(Exception):
    """Base exception for pydolphinscheduler."""


class PyDSParamException(PyDSBaseException):
    """Exception for pydolphinscheduler parameter verify error."""


class PyDSTaskNoFoundException(PyDSBaseException):
    """Exception for pydolphinscheduler workflow task no found error."""


class PyDSApiException(PyDSBaseException):
    """Exception for pydolphinscheduler REST API error."""

    def __init__(
        self,
        msg: str = "",
        code: str | int | None = None,
        status_code: int | None = None,
    ):
        self.msg = msg
        self.code = code
        self.status_code = status_code
        super().__init__(msg)


class PyDSAuthException(PyDSApiException):
    """Exception for pydolphinscheduler authentication or authorization error."""


class PyDSNotFoundException(PyDSApiException):
    """Exception for pydolphinscheduler resource not found error."""


class PyDSJavaGatewayException(PyDSApiException):
    """Deprecated alias for :class:`PyDSApiException`."""


class PyDSWorkflowNotAssignException(PyDSBaseException):
    """Exception for pydolphinscheduler workflow not assign error."""


class PyDSConfException(PyDSBaseException):
    """Exception for pydolphinscheduler configuration error."""


class PyResPluginException(PyDSBaseException):
    """Exception for pydolphinscheduler resource plugin error."""
