import sys
from pathlib import Path

import pytest

from mini_shell.commands import Session, split_command


def test_windows_paths_and_empty_arguments():
    line = r'"C:\Program Files\app.exe" C:\tmp\data "\\server\My Docs\" ""'
    assert split_command(line, windows=True) == [
        r"C:\Program Files\app.exe",
        r"C:\tmp\data",
        "\\\\server\\My Docs\\",
        "",
    ]


def test_sessions_are_independent(tmp_path):
    root = tmp_path.resolve()
    (root / "two words").mkdir()
    first, second = Session(root), Session(root)
    original = Path.cwd()
    assert first.execute('cd "two words"').status == 0
    assert first.execute("pwd").output == str(root / "two words")
    assert second.execute("pwd").output == str(root)
    assert Path.cwd() == original
    assert first.execute("cd ..").status == 0
    assert first.cwd == second.cwd


@pytest.mark.parametrize("target", ["missing", "file", "''", "loop"])
def test_failed_cd_preserves_directory(tmp_path, target):
    (tmp_path / "file").touch()
    if target == "loop":
        try:
            (tmp_path / "loop").symlink_to("loop")
        except OSError as exc:
            pytest.skip(f"Cannot create symlink: {exc}")
    session = Session(tmp_path)
    failed = session.execute(f"cd {target}")
    assert failed.status == 1 and failed.error
    assert session.cwd == tmp_path


@pytest.mark.parametrize("line", ["exit now", "cd x y", "pwd x", "'", "''", "a\0b"])
def test_bad_input_recovers(line):
    session = Session()
    failed = session.execute(line)
    assert failed.status == 2 and failed.error and not failed.stop
    assert session.execute("pwd").status == 0


def test_programs_run_in_the_session_directory(tmp_path):
    session = Session(tmp_path.resolve())
    check = "import os, sys; sys.exit(not os.path.samefile(os.getcwd(), sys.argv[1]))"
    assert session.execute(f'"{sys.executable}" -c "{check}" "{tmp_path}"').status == 0
    assert session.execute(f'"{sys.executable}" -c "raise SystemExit(3)"').status == 3
    assert session.execute("").status == 3
    assert session.execute("missing-xyz-123").status == 127


def test_removed_directory_recovers(tmp_path):
    root = tmp_path.resolve()
    (root / "gone").mkdir()
    session = Session(root)
    assert session.execute("cd gone").status == 0
    (root / "gone").rmdir()
    failed = session.execute(f'"{sys.executable}" -c pass')
    assert failed.status == 1 and "no longer exists" in failed.error
    assert session.execute("cd ..").status == 0
    assert session.cwd == root


def test_starting_directory_is_resolved():
    assert Session().cwd == Path.cwd().resolve()
