"""Smoke-test the current wheel outside the source checkout."""

import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
wheel = root / "dist" / f"mini_shell-{version}-py3-none-any.whl"
with TemporaryDirectory() as directory:
    env = Path(directory) / "env"
    subprocess.run(["uv", "venv", "--python", sys.executable, str(env)], check=True)
    windows = sys.platform == "win32"
    scripts = env / ("Scripts" if windows else "bin")
    python = scripts / ("python.exe" if windows else "python")
    subprocess.run(["uv", "pip", "install", "--python", str(python), str(wheel)], check=True)
    for command in (
        [str(scripts / ("mini-shell.exe" if windows else "mini-shell"))],
        [str(python), "-m", "mini_shell"],
    ):
        result = subprocess.run(
            command,
            cwd=directory,
            input="pwd\nexit\n",
            text=True,
            capture_output=True,
            check=True,
            timeout=10,
        )
        if Path(result.stdout.strip()).resolve() != Path(directory).resolve() or result.stderr:
            raise SystemExit(f"Unexpected output: {result}")
    print(f"Verified both entry points: {wheel.name}")
