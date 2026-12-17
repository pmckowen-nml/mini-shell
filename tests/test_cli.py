"""Exercise any installed implementation through its executable."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from mini_shell.__main__ import main

SHELL = os.environ.get("MINI_SHELL_BIN") or shutil.which("mini-shell")


def run(root, text):
    assert SHELL, "Install mini-shell and put its scripts directory on PATH"
    env = dict(os.environ, HOME=str(root), USERPROFILE=str(root))
    env["PATH"] = os.pathsep.join([str(root), os.environ["PATH"]])
    return subprocess.run(
        [SHELL],
        input=text,
        cwd=root,
        env=env,
        text=True,
        capture_output=True,
        timeout=5,
        check=False,
    )


@pytest.mark.skipif(os.name == "nt", reason="POSIX pseudo-terminal")
def test_interactive_terminal(tmp_path):
    import pexpect

    with pexpect.spawn(SHELL, cwd=str(tmp_path), encoding="utf8", timeout=5) as child:
        child.expect_exact("mini> ")
        child.sendline("pwd")
        child.expect_exact(f"{tmp_path.resolve()}\r\nmini> ")
        child.sendline("exit")
        child.expect(pexpect.EOF)
    assert child.exitstatus == 0


@pytest.mark.skipif(os.name == "nt", reason="POSIX script and executable bit")
def test_path_and_quoted_arguments_after_cd(tmp_path):
    root = tmp_path.resolve()
    child = root / "two words"
    child.mkdir()
    tool = root / "show-args"
    tool.write_text('#!/bin/sh\npwd\nprintf "<%s>\\n" "$PWD" "$@"\n')
    tool.chmod(0o755)
    commands = """cd "two words"\nshow-args 'a b' '' ';' '$HOME'\ncd\npwd\nexit\npwd\n"""
    result = run(root, commands)
    assert result.returncode == 0 and not result.stderr
    assert result.stdout.splitlines() == [
        str(child),
        f"<{child}>",
        "<a b>",
        "<>",
        "<;>",
        "<$HOME>",
        str(root),
    ]


def test_errors_go_to_stderr_and_loop_continues(tmp_path):
    result = run(tmp_path, "'\ncd missing\npwd\n")
    assert "syntax:" in result.stderr and "cd:" in result.stderr
    assert result.stdout.splitlines() == [str(tmp_path.resolve())]
    assert result.returncode == 0


def test_native_path_lookup_and_home(tmp_path):
    root = tmp_path.resolve()
    child = root / "two words"
    child.mkdir()
    python = Path(sys.executable).name
    script = "import os,sys; print(os.getcwd()); print(repr(sys.argv[1:]))"
    result = run(root, f'cd "{child}"\n{python} -c "{script}" "a b" ""\ncd\npwd\nexit\n')
    assert result.returncode == 0 and not result.stderr
    assert result.stdout.splitlines() == [str(child), "['a b', '']", str(root)]


def test_missing_executable(tmp_path):
    assert run(tmp_path, "missing-xyz-123\n").returncode == 127


@pytest.mark.skipif(os.name == "nt", reason="POSIX executable bit")
def test_non_executable(tmp_path):
    (tmp_path / "blocked").touch(mode=0o600)
    assert run(tmp_path, "blocked\nexit\n").returncode == 126


def test_exit_status(tmp_path):
    assert run(tmp_path, f'"{sys.executable}" -c "exit(23)"\n\nexit\n').returncode == 23


def test_loop_renders_results_in_process():
    result = CliRunner().invoke(main, input="'\npwd\nexit\n")
    assert result.exit_code == 0
    assert "syntax:" in result.stderr
    assert result.stdout.splitlines() == [str(Path.cwd().resolve())]
