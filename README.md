# Local Development Environment Switcher

| Milestones: M1 Project detection & config loading ✅ | M2 Shell hook integration ⏳ |

## Install
```bash
pip install -e .
```

## Usage
```bash
dev-env-switcher detect
dev-env-switcher init-shell
```

## Architecture
Python CLI using Click. Detects project type from config files (pyproject.toml, package.json, go.mod) and loads corresponding env config from `.dev-env.yaml` or `.env`. Shell hook installs `cd` wrapper via direnv or manual bashrc/zshrc injection.

## Demo
```bash
$ dev-env-switcher detect
📦 Project: my-python-app
🐍 Python: 3.11 (from pyproject.toml)
⚙️  Config: .dev-env.yaml loaded
```