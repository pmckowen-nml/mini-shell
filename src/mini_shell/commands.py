"""One line in, one result out. Only the child program owns its own streams."""

import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Result:
    status: int = 0
    output: str = ""
    error: str = ""
    stop: bool = False


@dataclass
class Session:
    cwd: Path = field(default_factory=lambda: Path.cwd().resolve())
    status: int = 0

    def execute(self, line: str) -> Result:
        try:
            argv = split_command(line, windows=os.name == "nt")
        except ValueError as exc:
            result = Result(2, error=f"syntax: {exc}")
        else:
            result = self._dispatch(argv)
        self.status = result.status
        return result

    def _dispatch(self, argv: list[str]) -> Result:
        if not argv:
            return Result(self.status)
        if not argv[0] or any("\x00" in word for word in argv):
            return Result(2, error="invalid command or argument")
        handler = _COMMANDS.get(argv[0])
        if handler is not None:
            return handler(self, argv[1:])
        return _run(argv, self.cwd)


def split_command(line: str, *, windows: bool) -> list[str]:
    if not windows:
        return shlex.split(line)
    # Keep both kinds of quotes for grouping, but preserve Windows path separators.
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.escape = ""
    return list(lexer)


def _cd(session: Session, args: list[str]) -> Result:
    if len(args) > 1:
        return Result(2, error="usage: cd [directory]")
    target = args[0] if args else "~"
    if not target:
        return Result(1, error="cd: empty directory name")
    path = session.cwd / os.path.expanduser(target)
    if not session.cwd.is_dir():
        # The current directory was removed: resolve "..", etc. by name instead.
        path = Path(os.path.normpath(path))
    try:
        path = path.resolve(strict=True)
        if not path.is_dir():
            return Result(1, error=f"cd: {target}: not a directory")
        if not os.access(path, os.X_OK):
            return Result(1, error=f"cd: {target}: permission denied")
    except (OSError, RuntimeError) as exc:
        return Result(1, error=f"cd: {exc}")
    session.cwd = path
    return Result()


def _pwd(session: Session, args: list[str]) -> Result:
    if args:
        return Result(2, error="usage: pwd")
    return Result(output=str(session.cwd))


def _exit(session: Session, args: list[str]) -> Result:
    if args:
        return Result(2, error="usage: exit")
    return Result(session.status, stop=True)


_COMMANDS = {"cd": _cd, "pwd": _pwd, "exit": _exit}


def _run(argv: list[str], cwd: Path) -> Result:
    env = dict(os.environ, PWD=str(cwd))
    try:
        if os.name == "nt":
            # Windows searches relative to the parent, even with subprocess cwd set.
            name = argv[0]
            if os.path.dirname(name):
                name = str(cwd / name)
            search = os.pathsep.join(str(cwd / p) for p in os.get_exec_path())
            executable = shutil.which(name, path=search)
            if executable is None:
                return Result(127, error=f"{argv[0]}: command not found")
            argv = [executable, *argv[1:]]
        child = subprocess.run(argv, cwd=cwd, env=env, check=False)
    except FileNotFoundError as exc:
        if exc.filename == cwd or exc.filename == str(cwd):
            return Result(1, error=f"{cwd}: working directory no longer exists")
        return Result(127, error=f"{argv[0]}: command not found")
    except OSError as exc:
        return Result(126, error=f"{argv[0]}: {exc.strerror}")
    code = child.returncode
    return Result(code if code >= 0 else 128 - code)
