import pathlib

from local_dev_env_switcher.shell import detect_project, activation_script, hook_script


def test_detect_python_project(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'x'\n")
    assert detect_project(tmp_path)["project_type"] == "Python"


def test_detect_node_project(tmp_path):
    (tmp_path / "package.json").write_text('{}\n')
    assert detect_project(tmp_path)["project_type"] == "Node.js"


def test_detect_unknown_project(tmp_path):
    assert detect_project(tmp_path) == {}


def test_activate_unknown_project(tmp_path, monkeypatch):
    assert activation_script(tmp_path) is None


def test_hook_script_contains_activate():
    script = hook_script("bash")
    assert "_ldes_activate" in script
    assert "dev-env-switcher activate" in script


def test_hook_script_raises_on_bad_shell():
    try:
        hook_script("fish")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for unsupported shell")
