#!/usr/bin/env python3
"""Collection build helper. Chart, image and rke2 release bumps run through Renovate (renovate.json)."""

from pathlib import Path
from subprocess import CalledProcessError, run
from typing import Annotated

import pydantic
import typer
import yaml
from deepmerge import always_merger as merger
from ruamel.yaml import YAML

DEFAULT_GALAXY_PATH = Path("galaxy.yml")
DEFAULT_ARGOCD_PATH = Path("roles/components/defaults/main/argocd.yml")
YAML_LINE_LENGTH = 160  # keep dumped yaml within the .yamllint line-length budget


class Collection(pydantic.BaseModel):
    """Pydantic model representing an Ansible Galaxy collection."""

    name: str
    version: str


def collection_version(path: Path) -> str:
    """Get the version of the collection from galaxy.yml."""
    try:
        if path.exists() and path.is_file():
            with path.open("r") as f:
                collection = Collection(**yaml.safe_load(f))  # pyright: ignore[reportAny]
                return str(collection.version)
    except FileNotFoundError as e:
        typer.echo(f"Error reading {path}: {e}")
    except yaml.YAMLError as e:
        typer.echo(f"Error parsing {path}: {e}")
    except AttributeError as e:
        typer.echo(f"Error parsing Collection metadata: {e}")
    return ""


def argocd_version(path: Path) -> str:
    """Get the version of the collection from galaxy.yml."""
    try:
        if path.exists() and path.is_file():
            with path.open("r") as f:
                data = yaml.safe_load(f)  # pyright: ignore[reportAny]
                return str(data.get("rke2_argocd_apps_pokerops_revision", ""))  # pyright: ignore[reportAny]
    except FileNotFoundError as e:
        typer.echo(f"Error reading {path}: {e}")
    except yaml.YAMLError as e:
        typer.echo(f"Error parsing {path}: {e}")
    return ""


def yaml_attribute_update(file: Path, attribute: dict) -> None:  # pyright: ignore[reportMissingTypeArgument, reportUnknownParameterType]
    """Update attribute in yaml file."""
    ruamel = YAML(typ="rt")
    ruamel.preserve_quotes = True  # type: ignore
    ruamel.explicit_start = True  # type: ignore
    ruamel.width = YAML_LINE_LENGTH  # type: ignore
    ruamel.indent(mapping=2, sequence=4, offset=2)  # pyright: ignore[reportUnknownMemberType]
    try:
        with file.open("r") as f:
            app_current = ruamel.load(f)  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
            app_updated = merger.merge(  # pyright: ignore[reportUnknownVariableType]
                app_current.copy(),  # pyright: ignore[reportUnknownArgumentType, reportUnknownMemberType]
                attribute,  # pyright: ignore[reportUnknownArgumentType]
            )
        with file.open("w") as f:
            ruamel.dump(app_updated, f)  # pyright: ignore[reportUnknownMemberType]
            f.flush()
    except AttributeError as e:
        typer.echo(f"Error opening file {file}: {e}")


app = typer.Typer(help="Build the collection")


@app.callback()
def callback() -> None:
    """Keep build a named subcommand (rke2 build) rather than the default command."""


@app.command()
def build(
    galaxy_path: Path = DEFAULT_GALAXY_PATH,
    argocd_path: Path = DEFAULT_ARGOCD_PATH,
    check: Annotated[bool, typer.Option(help="Fail on version drift instead of updating")] = False,
) -> None:
    """Build the application."""
    _collection_version = collection_version(galaxy_path)
    assert _collection_version, f"Collection version not found in {galaxy_path}"
    _argocd_version = argocd_version(argocd_path)
    assert _argocd_version, f"ArgoCD version not found in {argocd_path}"
    if _argocd_version != _collection_version:
        if check:
            typer.echo(
                f"ArgoCD version {_argocd_version} does not match collection version {_collection_version}, please run 'just build-fix' and commit changes",
                err=True,
            )
            exit(1)
        typer.echo(f"Updating ArgoCD version from {_argocd_version} to {_collection_version}.")
        yaml_attribute_update(argocd_path, {"rke2_argocd_apps_pokerops_revision": _collection_version})
    else:
        typer.echo(f"ArgoCD version {_argocd_version} is already up to date.")

    try:
        typer.echo("Building Ansible Galaxy collection...")
        result = run(["ansible-galaxy", "collection", "build", "--force"], check=True, capture_output=True, text=True)
        typer.echo("Collection built successfully!")
        if result.stdout:
            typer.echo(result.stdout.strip())
    except CalledProcessError as e:
        typer.echo(f"Error building collection: {e}", err=True)
        exit(1)
    except FileNotFoundError:
        typer.echo("ansible-galaxy command not found. Please ensure Ansible is installed.", err=True)
        exit(1)


def main() -> None:
    """Run the CLI."""
    app()


if __name__ == "__main__":
    main()
