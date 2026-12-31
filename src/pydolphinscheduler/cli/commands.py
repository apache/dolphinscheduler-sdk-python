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

"""Commands line interface's command of pydolphinscheduler."""

import ast
import difflib
import importlib.resources
import runpy
from pathlib import Path

import click
from click import echo

import pydolphinscheduler
from pydolphinscheduler.configuration import (
    get_single_config,
    init_config_file,
    set_single_config,
)

version_option_val = ["major", "minor", "micro"]
_EXAMPLES_PACKAGE = "pydolphinscheduler.examples"


@click.group()
def cli():
    """Apache DolphinScheduler Python API's command line interface."""


@cli.command()
@click.option(
    "--part",
    "-p",
    required=False,
    type=click.Choice(version_option_val, case_sensitive=False),
    multiple=False,
    help="The part of version your want to get.",
)
def version(part: str) -> None:
    """Show current version of pydolphinscheduler."""
    if part:
        idx = version_option_val.index(part)
        echo(f"{pydolphinscheduler.__version__.split('.')[idx]}")
    else:
        echo(f"{pydolphinscheduler.__version__}")


@cli.command()
@click.option(
    "--init",
    "-i",
    is_flag=True,
    help="Initialize and create configuration file to `PYDS_HOME`.",
)
@click.option(
    "--set",
    "-s",
    "setter",
    multiple=True,
    type=click.Tuple([str, str]),
    help="Set specific setting to config file."
    "Use multiple ``--set <KEY> <VAL>`` options to set multiple configs",
)
@click.option(
    "--get",
    "-g",
    "getter",
    multiple=True,
    type=str,
    help="Get specific setting from config file.Use multiple ``--get <KEY>`` options to get multiple configs",
)
def config(getter, setter, init) -> None:
    """Manage the configuration for pydolphinscheduler."""
    if init:
        init_config_file()
    elif getter:
        click.echo("The configuration query as below:\n")
        configs_kv = [f"{key} = {get_single_config(key)}" for key in getter]
        click.echo("\n".join(configs_kv))
    elif setter:
        for key, val in setter:
            set_single_config(key, val)
        click.echo("Set configuration done.")


@cli.command()
@click.option(
    "--yaml_file",
    "-f",
    required=True,
    help="YAML file path",
    type=click.Path(exists=True),
)
def yaml(yaml_file) -> None:
    """Create workflow using YAML file."""
    from pydolphinscheduler.core.yaml_workflow import create_workflow

    create_workflow(yaml_file)


def _iter_example_resources():
    """Return a sorted mapping of example name -> Traversable resource."""
    examples_dir = importlib.resources.files(_EXAMPLES_PACKAGE)
    resources = {}
    for entry in examples_dir.iterdir():
        if entry.is_file() and entry.name.endswith(".py") and entry.name != "__init__.py":
            resources[entry.name[:-3]] = entry
    return dict(sorted(resources.items()))


def _resolve_example(name: str):
    """Resolve an example name (with or without ``.py``) to ``(name, resource)``."""
    normalized = name[:-3] if name.endswith(".py") else name
    examples = _iter_example_resources()
    if normalized in examples:
        return normalized, examples[normalized]

    matches = difflib.get_close_matches(normalized, examples.keys(), n=3)
    hint = f" Did you mean: {', '.join(matches)}?" if matches else ""
    raise click.ClickException(
        f"Example '{name}' not found.{hint} "
        "Run 'pydolphinscheduler example list' to see all available examples."
    )


def _get_example_summary(resource) -> str:
    """Extract the first line of an example module's docstring without executing it."""
    try:
        tree = ast.parse(resource.read_text(encoding="utf-8"))
        docstring = ast.get_docstring(tree) or ""
    except (OSError, SyntaxError):
        return ""
    for line in docstring.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


@cli.group()
def example():
    """List, inspect, copy, or run built-in workflow examples."""


@example.command("list")
def list_examples() -> None:
    """List all built-in workflow examples."""
    examples = _iter_example_resources()
    if not examples:
        echo("No built-in examples found.")
        return

    width = max(len(name) for name in examples) + 2
    for name, resource in examples.items():
        summary = _get_example_summary(resource)
        if summary:
            echo(f"{name:<{width}}{summary}")
        else:
            echo(name)


@example.command("run")
@click.argument("name")
def run_example(name: str) -> None:
    """Run a built-in workflow example by NAME."""
    resolved, _ = _resolve_example(name)
    echo(f"Running example '{resolved}'...")
    runpy.run_module(f"{_EXAMPLES_PACKAGE}.{resolved}", run_name="__main__")
    echo(f"Example '{resolved}' finished.")


@example.command("show")
@click.argument("name")
def show_example(name: str) -> None:
    """Print the source code of a built-in workflow example."""
    _, resource = _resolve_example(name)
    echo(resource.read_text(encoding="utf-8"), nl=False)


@example.command("copy")
@click.argument("name")
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="Destination file or directory path. Defaults to './<NAME>.py'.",
)
@click.option(
    "--force",
    "-f",
    is_flag=True,
    help="Overwrite destination file if it already exists.",
)
def copy_example(name: str, output: Path | None, force: bool) -> None:
    """Copy a built-in workflow example to a local file for customization."""
    resolved, resource = _resolve_example(name)
    target = Path(f"{resolved}.py") if output is None else output
    if target.exists() and target.is_dir():
        target = target / f"{resolved}.py"
    if target.exists() and not force:
        raise click.ClickException(f"Destination '{target}' already exists. Use --force to overwrite.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(resource.read_text(encoding="utf-8"), encoding="utf-8")
    echo(f"Copied example '{resolved}' to '{target}'.")
