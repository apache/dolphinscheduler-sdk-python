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

"""Test command line interface subcommand `example`."""

from unittest.mock import patch

import pytest

from pydolphinscheduler.cli.commands import cli
from tests.testing.cli import CliTestWrapper


def test_example_list():
    """Test subcommand `example list` lists built-in examples without `__init__`."""
    cli_test = CliTestWrapper(cli, ["example", "list"])
    cli_test.assert_success(output="tutorial", fuzzy=True)
    assert "tutorial_decorator" in cli_test.result.output
    assert "__init__" not in cli_test.result.output


@pytest.mark.parametrize("name", ["tutorial", "tutorial.py"])
@patch("pydolphinscheduler.cli.commands.runpy.run_module")
def test_example_run(mock_run_module, name: str):
    """Test subcommand `example run` runs the resolved example module."""
    cli_test = CliTestWrapper(cli, ["example", "run", name])
    cli_test.assert_success(output="Example 'tutorial' finished.", fuzzy=True)
    mock_run_module.assert_called_once_with(
        "pydolphinscheduler.examples.tutorial",
        run_name="__main__",
    )


def test_example_run_not_found():
    """Test subcommand `example run` reports helpful error on unknown example."""
    cli_test = CliTestWrapper(cli, ["example", "run", "tutoral"])
    cli_test.assert_fail(ret_code=1, output="Example 'tutoral' not found.", fuzzy=True)
    assert "Did you mean: tutorial" in cli_test.result.output


def test_example_show():
    """Test subcommand `example show` prints the example source code."""
    cli_test = CliTestWrapper(cli, ["example", "show", "tutorial"])
    cli_test.assert_success(
        output="from pydolphinscheduler.core.workflow import Workflow",
        fuzzy=True,
    )


def test_example_copy_default_and_force(tmp_path, monkeypatch):
    """Test subcommand `example copy` to current directory and `--force`."""
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "tutorial.py"

    cli_test = CliTestWrapper(cli, ["example", "copy", "tutorial"])
    cli_test.assert_success(
        output="Copied example 'tutorial' to 'tutorial.py'.",
        fuzzy=True,
    )
    assert target.exists()
    assert "Workflow(" in target.read_text(encoding="utf-8")

    target.write_text("# modified", encoding="utf-8")
    cli_fail = CliTestWrapper(cli, ["example", "copy", "tutorial"])
    cli_fail.assert_fail(ret_code=1, output="already exists", fuzzy=True)

    cli_force = CliTestWrapper(cli, ["example", "copy", "tutorial", "--force"])
    cli_force.assert_success(
        output="Copied example 'tutorial' to 'tutorial.py'.",
        fuzzy=True,
    )
    assert "Workflow(" in target.read_text(encoding="utf-8")


def test_example_copy_output_dir(tmp_path):
    """Test subcommand `example copy --output` with a target directory."""
    dest_dir = tmp_path / "dest"
    dest_dir.mkdir()
    cli_test = CliTestWrapper(cli, ["example", "copy", "tutorial", "-o", str(dest_dir)])
    cli_test.assert_success(fuzzy=True)
    assert (dest_dir / "tutorial.py").exists()
