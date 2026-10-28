"""CLI entry point for the Local Development Environment Switcher."""

import click

CONTEXT_SETTINGS = dict(help_option_names=["--help", "-h"])


@click.group(context_settings=CONTEXT_SETTINGS)
def cli():
    """Manage multiple development environments with different Python versions, virtual environments, and configurations."""
    pass


@cli.group()
def detect():
    """Detect project type and loaded configuration."""
    pass


@detect.command()
def project():
    """Detect project type (Python, Node, Go) from config files and show loaded configuration."""
    # Simple heuristic: look for config files in current directory
    import pathlib
    cwd = pathlib.Path.cwd()
    config = {}

    # Check for Python project
    if (cwd / "pyproject.toml").exists():
        config["python_version"] = "3.11"  # simplified; real impl would parse actual version
        config["project_type"] = "Python"
    elif (cwd / "setup.py").exists():
        config["project_type"] = "Python"
    elif (cwd / "requirements.txt").exists():
        config["project_type"] = "Python"

    # Check for Node.js project
    if (cwd / "package.json").exists():
        config["project_type"] = "Node.js"

    # Check for Go project
    if (cwd / "go.mod").exists():
        config["project_type"] = "Go"

    if not config:
        click.echo("No recognized project type detected.", err=True)
        return

    # Show loaded configuration
    click.echo(f"📦 Project: {cwd.name}")
    for key, value in config.items():
        click.echo(f"🐍 {key}: {value}")


@cli.group()
def init():
    """Initialize shell integration."""
    pass


@init.command()
def shell():
    """Install shell hooks for automatic environment loading when entering a project directory."""
    click.echo("Shell hook integration placeholder — add direnv or manual injection instructions here.")


@cli.command()
def version():
    """Show version."""
    click.echo(f"local-dev-env-switcher {__version__}")


if __name__ == "__main__":
    cli()