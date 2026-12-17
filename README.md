# mini-shell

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
mini> python -c "print('hello')"
hello
mini> exit
```

`pwd` prints your home directory. Quote paths with spaces, for example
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

## Build and verify the package

```sh
uv build
uv run --locked python scripts/check_wheel.py
```

`dist/` contains the wheel and source archive. The smoke check installs the wheel
in a temporary environment and runs both entry points outside the repository.

## Install, update and remove

**Current user, available from any directory** (all platforms):

```sh
uv tool install .
uv tool update-shell
```

Open a new terminal and run `mini-shell --help`. After pulling new source,
run `uv tool install --reinstall .` from the checkout. Remove it with
`uv tool uninstall mini-shell`.

**All users on macOS or Linux:** use an administrator-managed virtual environment
and a launcher in `/usr/local/bin`. Build the wheel first. Use an available
launcher name and an administrator-controlled installation directory.

```sh
sudo python3 -m venv /opt/mini-shell
sudo /opt/mini-shell/bin/python -m pip install --upgrade dist/mini_shell-0.2.0-py3-none-any.whl
sudo mkdir -p /usr/local/bin
sudo ln -s /opt/mini-shell/bin/mini-shell /usr/local/bin/mini-shell
```

For updates repeat the pip command with the new wheel. To uninstall, remove
the symlink you created and run `sudo /opt/mini-shell/bin/python -m pip uninstall mini-shell`.

**All users on Windows:** in an elevated PowerShell with Python installed for
all users, create a shared environment under Program Files:

```powershell
py -3.12 -m venv 'C:\Program Files\MiniShell'
& 'C:\Program Files\MiniShell\Scripts\python.exe' -m pip install --upgrade .\dist\mini_shell-0.2.0-py3-none-any.whl
```

Add `C:\Program Files\MiniShell\Scripts` to the system `Path` in **Environment
Variables**, then open a new terminal. Repeat the install command with a newer
wheel to update. To remove, run the same interpreter with `-m pip uninstall mini-shell`
and remove the Path entry. Verify either system installation with `mini-shell --help`.

## Make shortcuts

Run `make help` for the target list. GNU Make is optional on Windows.

| Target | Purpose |
| --- | --- |
| `make install`, `make run` | Sync the locked project environment; launch the shell |
| `make test`, `make coverage` | Run tests or collect coverage |
| `make lint`, `make format`, `make typecheck` | Check style, apply formatting, or check types |
| `make check` | Type-check, build, test and lint |
| `make build` or `make package` | Build both distributions |
| `make wheel`, `make sdist`, `make smoke` | Build one format or build and test a clean wheel install |
| `make install-user`, `make update`, `make uninstall` | Manage the per-user uv tool from this checkout |
| `make install-system`, `make update-system`, `make uninstall-system` | Run pip with the chosen interpreter; supply `PYTHON=/opt/mini-shell/bin/python` and appropriate permissions. Set up the shared launcher separately as above. |
| `make upgrade-deps` | Refresh `uv.lock` and sync the development environment |
| `make docker-build`, `make docker-run`, `make docker-test` | Build, launch or test the container |

[CLI reference](docs/cli.md) · [Design](docs/architecture.md) · [Development](docs/PLAYBOOK.md)
