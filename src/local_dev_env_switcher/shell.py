"""Shell hook generation and environment activation logic.

The hook wraps ``cd`` so that entering a project directory automatically
detects the project type and loads the matching environment (Python venv,
dotenv file, etc.).  The heavy lifting lives here so it can be unit-tested;
the generated shell script is just a thin wrapper that calls back into the
CLI (``dev-env-switcher activate``) to obtain the commands to source.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
from typing import Optional

# Config files that mark a project as belonging to a given ecosystem.
_PYTHON_MARKERS = ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt")
_NODE_MARKERS = ("package.json",)
_GO_MARKERS = ("go.mod",)


def detect_project(cwd: str | pathlib.Path = ".") -> dict:
    """Detect the project type from config files in *cwd*.

    Returns a dict with at most a ``project_type`` key (one of
    ``"Python"``, ``"Node.js"``, ``"Go"``).  An empty dict means no
    recognised project was found.
    """
    cwd = pathlib.Path(cwd).resolve()
    config: dict = {}

    if any((cwd / m).exists() for m in _PYTHON_MARKERS):
        config["project_type"] = "Python"
    if any((cwd / m).exists() for m in _NODE_MARKERS):
        config["project_type"] = "Node.js"
    if any((cwd / m).exists() for m in _GO_MARKERS):
        config["project_type"] = "Go"

    return config


def _python_venv_activate(cwd: pathlib.Path) -> Optional[str]:
    """Return a ``source`` line for the project venv, creating it if needed."""
    venv_dir = cwd / ".venv"
    if not venv_dir.exists():
        subprocess.run(
            [sys.executable, "-m", "venv", str(venv_dir)],
            check=False,
            capture_output=True,
        )
    activate = venv_dir / "bin" / "activate"
    if activate.exists():
        return f"source {activate}"
    return None


def activation_script(cwd: str | pathlib.Path = ".") -> Optional[str]:
    """Return shell commands that activate the environment for *cwd*.

    The result is meant to be ``eval``'d by the shell.  Returns ``None``
    when *cwd* is not a recognised project.
    """
    cwd = pathlib.Path(cwd).resolve()
    cfg = detect_project(cwd)
    if not cfg:
        return None

    lines: list[str] = []

    if cfg.get("project_type") == "Python":
        line = _python_venv_activate(cwd)
        if line:
            lines.append(line)

    env_file = cwd / ".env"
    if env_file.exists():
        lines.append(f"set -a; source {env_file}; set +a")

    return "\n".join(lines) if lines else None


# ---------------------------------------------------------------------------
# Shell hook scripts
# ---------------------------------------------------------------------------

_BASH_HOOK = """\
# >>> local-dev-env-switcher shell hook >>>
_ldes_activate() {
    local out
    out="$(dev-env-switcher activate 2>/dev/null)"
    if [[ -n "$out" ]]; then
        eval "$out"
        echo "✓ Environment loaded for $(basename "$PWD")"
    fi
}
_ldes_cd() {
    builtin cd "$@" || return
    _ldes_activate
}
alias cd=_ldes_cd
# <<< local-dev-env-switcher shell hook <<<
"""

_ZSH_HOOK = _BASH_HOOK  # zsh is backwards-compatible with the same body

_RC_FILES = {
    "bash": ["~/.bashrc", "~/.bash_profile"],
    "zsh": ["~/.zshrc"],
}


def hook_script(shell: str = "bash") -> str:
    """Return the shell hook source-able script for *shell*."""
    if shell == "zsh":
        return _ZSH_HOOK
    if shell == "bash":
        return _BASH_HOOK
    raise ValueError(f"Unsupported shell: {shell!r} (expected 'bash' or 'zsh')")


def _marker(shell: str) -> tuple[str, str]:
    return ("# >>> local-dev-env-switcher shell hook >>>",
            "# <<< local-dev-env-switcher shell hook <<<")


def install_hook(shell: str = "bash", global_install: bool = False) -> str:
    """Append the hook to the first matching RC file.

    Returns the path of the RC file that was updated.  Raises ``RuntimeError``
    if no suitable RC file exists.
    """
    script = hook_script(shell)
    start, end = _marker(shell)
    candidates = _RC_FILES[shell]
    if not global_install:
        candidates = [pathlib.Path.cwd() / f".{shell}rc"] + candidates

    for raw in candidates:
        path = pathlib.Path(raw).expanduser()
        if not path.exists() and raw != candidates[-1]:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text() if path.exists() else ""
        if start in existing:
            # Already installed — replace the block in place.
            before = existing[: existing.index(start)]
            after = existing[existing.index(end) + len(end):]
            new = before + script + after
        else:
            new = existing.rstrip() + "\n\n" + script
        path.write_text(new)
        return str(path)

    raise RuntimeError(
        f"No {shell} RC file found — run with --global or create one first."
    )


def rc_snippet(shell: str = "bash") -> str:
    """One-liner to add to an RC file for manual installation."""
    return f'eval "$(dev-env-switcher hook {shell})"'