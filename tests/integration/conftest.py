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

"""py.test conftest.py file for package integration test."""

import logging
import os
import sys

import pytest

from tests.testing.docker_wrapper import DockerWrapper

logger = logging.getLogger(__name__)


@pytest.fixture(scope="package", autouse=True)
def docker_setup_teardown():
    """Fixture for whole package tests, Set up and teardown docker env.

    Fixture in file named ``conftest.py`` with ``scope=package`` could be auto import in the
    whole package, and with attribute ``autouse=True`` will be auto-use for each test cases.

    .. seealso::
        For more information about conftest.py see:
        https://docs.pytest.org/en/latest/example/simple.html#package-directory-level-fixtures-setups
    """
    if os.environ.get("skip_launch_docker") == "true":
        yield True
    else:
        image = os.environ.get("DS_DOCKER_IMAGE", "apache/dolphinscheduler-standalone-server:dev")
        ds_version = os.environ.get("DS_VERSION", "")
        env = {
            "MASTER_SERVER_LOAD_PROTECTION_ENABLED": "false",
            "WORKER_SERVER_LOAD_PROTECTION_ENABLED": "false",
        }
        # DS <= 3.1 defaults resource.storage.type to NONE; enable local FS so resource tests run.
        if ds_version.startswith(("3.0", "3.1")) or image.endswith((":3.0.6", ":3.1.9")):
            env["RESOURCE_STORAGE_TYPE"] = "HDFS"
            env["FS_DEFAULT_FS"] = "file:///"
        docker_wrapper = DockerWrapper(
            image=image,
            container_name="ci-dolphinscheduler-standalone-server",
            environment=env,
        )
        if not docker_wrapper.images_exists:
            docker_wrapper._client.images.pull(image)
        ports = {"12345/tcp": 12345}
        container = docker_wrapper.run_until_log(log="Started ServerConnector", tty=True, ports=ports)
        assert container is not None
        from pydolphinscheduler.client import DolphinClient

        with DolphinClient() as client:
            if client.tenants.get_by_code("default") is None:
                try:
                    client.tenants.create("default", "default tenant")
                except Exception:
                    pass
        yield
        container_logs = container.logs().decode("utf-8", errors="replace")
        error_lines = [
            line
            for line in container_logs.splitlines()
            if any(k in line for k in ("ERROR", "Exception", "Caused by", "at org.apache.dolphinscheduler"))
        ]
        if error_lines:
            sys.__stderr__.write("\n=== Container ERROR logs (last 80 lines) ===\n")
            sys.__stderr__.write("\n".join(error_lines[-80:]) + "\n")
            sys.__stderr__.flush()
        logger.info(
            "Finished integration tests run, Container logs: %s",
            container_logs,
        )
        docker_wrapper.remove_container()
