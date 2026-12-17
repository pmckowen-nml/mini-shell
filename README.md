# mini-shell

[![Native platforms](https://github.com/pmckowen-nml/mini-shell/actions/workflows/test.yml/badge.svg)](https://github.com/pmckowen-nml/mini-shell/actions/workflows/test.yml)

Run programs on your `PATH`, with `cd`, `pwd` and `exit` built in. Run all
commands below from the repository root. Make is optional.

An earlier design of the same shell, built around a service layer and an injected
OS adapter, is in [mini-shell-service-layer](https://github.com/pmckowen-nml/mini-shell-service-layer).

[CLI reference](docs/cli.md) · [Design decisions](docs/architecture.md) · [Implementation and test results](docs/verification.md)

## Quick start: Windows, macOS or Linux

With [uv](https://docs.astral.sh/uv/getting-started/installation/), run the same
commands in PowerShell, Command Prompt, bash or zsh. uv can download Python 3.12.

```sh
uv run --locked --python 3.12 mini-shell
```

```text
mini> cd
mini> pwd
/home/you
mini> python -c "print('hello')"
hello
mini> exit
```

`pwd` prints your home directory (`/home/you` above). Quote paths with spaces, for example
`cd "C:\Program Files"` on Windows or `cd "/Applications"` on macOS.
Windows preserves backslashes. To invoke a command interpreter's own built-in,
run its interpreter explicitly, e.g. `cmd.exe /c dir` on Windows.

## Run directly with Python and pip

Use Python 3.12 or later. These commands install the checkout in editable mode
in `.venv` and run the module. No activation is required.

**Windows (PowerShell or cmd)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m mini_shell
```

**macOS and Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m mini_shell
```

The corresponding installed commands are `.\.venv\Scripts\mini-shell.exe`
and `.venv/bin/mini-shell`. Append `--help` for startup help.

## Run in Docker on any host

Use Docker Engine on Linux or Docker Desktop in **Linux container mode** on
Windows or macOS. These commands work in PowerShell and Unix terminals:

```sh
docker build -t mini-shell:v2 .
docker run --rm -it mini-shell:v2
```

Try `cd /tmp`, `pwd`, `whoami`, then `exit`. Expect `/tmp` and `shell`.
The shell sees the container's programs and filesystem. It runs as an
unprivileged Linux user, even on a Windows host.

## Run the tests

On all three platforms, with uv:

```sh
uv sync --locked
uv run --locked pytest -q -rs
uv run --locked pytest --cov=mini_shell --cov-report=term-missing
uv run --locked mypy src
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

For pip-only setups, activate the environment above (`. .venv/bin/activate`
on Unix, `.\.venv\Scripts\Activate.ps1` in PowerShell or `.venv\Scripts\activate.bat`
in cmd), then run `python -m pip install pytest pexpect` and `python -m pytest -q -rs`.
Activation places the console script on PATH. POSIX terminal and permission tests
are skipped on Windows. The symlink test needs permission to create links.

To run the Linux suite without installing Python locally:

```sh
docker build --target test -t mini-shell:v2-test .
docker run --rm mini-shell:v2-test
```

## Install, package and develop

- [Installation and packaging](docs/install.md): per-user with `uv tool install .`,
  or for all users on macOS, Linux or Windows. Also covers building the wheel.
- [Development](docs/PLAYBOOK.md): Make targets and focused test runs.

[CLI reference](docs/cli.md) · [Design](docs/architecture.md) · [Development](docs/PLAYBOOK.md)
