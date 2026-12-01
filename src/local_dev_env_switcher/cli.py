"""CLI entry point for the Local Development Environment Switcher."""

from __future__ import annotations

import pathlib

import click

from .shell import (
    activation_script,
    detect_project,
    hook_script,
    install_hook,
    rc_snippet,
)

try:  # __version__ is injected by the package
    from . import __version__
except ImportError:  # pragma: no cover - fallback during development
    __version__ = "0.1.0"

CONTEXT_SETTINGS = dict(help_option_names=["--help", "-h"])


@click.group(context_settings=CONTEXT_SETTINGS)
def cli():
    """Manage multiple development environments with different Python versions,
    virtual environments, and configurations."""
    pass


# ---------------------------------------------------------------------------
# detect group
# ---------------------------------------------------------------------------

@cli.group()
def detect():
    """Detect project type and loaded configuration."""
    pass


@detect.command()
def project():
    """Detect project type (Python, Node, Go) from config files and show loaded configuration."""
    cwd = pathlib.Path.cwd()
    config = detect_project(cwd)

    if not config:
        click.echo("No recognised project type detected.", err=True)
        return

    click.echo(f"📦 Project: {cwd.name}")
    for key, value in config.items():
        click.echo(f"🐍 {key}: {value}")


# ---------------------------------------------------------------------------
# init group
# ---------------------------------------------------------------------------

@cli.group()
def init():
    """Initialize shell integration."""
    pass


@init.command("shell")
@click.option(
    "--shell",
    type=click.Choice(["bash", "zsh"], case_sensitive=False),
    default="bash",
    show_default=True,
    help="Shell to generate the hook for.",
)
@click.option(
    "--global",
    "global_install",
    is_flag=True,
    help="Install into the user's shell RC file instead of the project-local one.",
)
def init_shell(shell, global_install):
    """Install shell hooks for automatic environment loading on ``cd``."""
    path = install_hook(shell=shell.lower(), global_install=global_install)
    target = "global" if global_install else f"project-local ({path})"
    click.echo(f"✓ Shell hook installed for {shell} ({target}).")
    click.echo(f"  Source your shell config or restart your shell to activate.")
    click.echo("  Example: source ~/.bashrc")


@init.command("rc")
@click.option("--shell", type=click.Choice(["bash", "zsh"]), default="bash")
def init_rc(shell):
    """Print a one-liner to manually add to your shell RC file."""
    click.echo(rc_snippet(shell.lower()))


# ---------------------------------------------------------------------------
# hook command — used by the installed shell hook itself
# ---------------------------------------------------------------------------

@cli.command()
@click.argument("shell", type=click.Choice(["bash", "zsh"], case_sensitive=False))
@click.argument("cwd", default=".")
def hook(shell, cwd):
    """Print the shell hook script for *shell* (eval-able)."""
    click.echo(hook_script(shell))


@cli.command(name="activate")
@click.argument("cwd", default=".")
def activate(cwd):
    """Print environment-activation commands for *cwd* (eval-able).

    Used by the shell hook after each ``cd``.  Exits non-zero when no
    recognised project exists in *cwd*.
    """
    script = activation_script(cwd)
    if not script:
        click.echo(
            "No environment to activate here.",
            err=True,
        )
        raise click.exceptions.Exit(code=1)
    click.echo(script)


# ---------------------------------------------------------------------------
# version
# ---------------------------------------------------------------------------

@cli.command()
def version():
    """Show version."""
    click.echo(f"local-dev-env-switcher {__version__}")


if __name__ == "__main__":
    cli()
