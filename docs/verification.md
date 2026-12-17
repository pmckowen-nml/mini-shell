# mini-shell 0.2.1: implementation and verification

The shell reads one line, runs one foreground command, and returns to the
prompt. The following table connects each requirement to code and observable
behavior. See the [README](../README.md) to run it, the [installation guide](install.md)
to install it, and the [design notes](architecture.md) for trade-offs.

| Requirement | Implementation | Evidence |
| --- | --- | --- |
| Interactive prompt | [Click entry point](../src/mini_shell/__main__.py) | A pseudo-terminal test waits for `mini> `, sends `pwd`, checks the next prompt and exits. |
| Run programs on PATH | [`_run`](../src/mini_shell/commands.py) | A child invoked by name reports its working directory and arguments, including a quoted space and an empty string. |
| `cd` and `pwd` | [`Session`, `_cd`, `_pwd`](../src/mini_shell/commands.py) | Two sessions navigate independently. A failed `cd` preserves the old path. Bare `cd` returns home. |
| `exit` and EOF | [`_exit`](../src/mini_shell/commands.py) and the input loop | A child exits with 23. A blank line and `exit` preserve that status. EOF after a missing program returns 127. |
| Recover from errors | `Result` and the CLI | Invalid quoting and a missing directory produce diagnostics on stderr; the next `pwd` still writes to stdout. |

## Verification record · 2026-12-17 (0.2.1)

| Environment or check | Observed result |
| --- | --- |
| Windows, Python 3.12 ([CI](https://github.com/pmckowen-nml/mini-shell/actions/workflows/test.yml), `windows-latest`) | 20 tests passed; 3 POSIX-only tests skipped. Strict mypy, Ruff lint and format checks passed. The wheel installed and both entry points ran outside the checkout. |
| macOS, Python 3.12 (CI `macos-15-intel`, and locally on Apple Silicon) | 23 tests passed, plus the same type, lint and wheel checks. |
| Linux, Python 3.12 (CI `ubuntu-latest`) | 23 tests passed, plus the same type, lint and wheel checks. |
| Linux container (CI `docker` job, and locally) | The test image passed 23 tests. The runtime image printed `/tmp` and `shell` after `cd /tmp`, `pwd`, `whoami`. |
| Install lifecycle (locally) | Install, update and uninstall passed in isolated uv tool and pip environments. Shared-machine permissions and system PATH edits were not exercised. |

Native Windows CI found one bug before this release: at startup `pwd` printed an
8.3 short path (`RUNNER~1`) while `cd` stored the long form. The session now
resolves its starting directory, and a test covers it.

## Reproduce the checks

From the repository root with uv, Make and a running Docker engine:

```sh
make check smoke
make docker-test docker-build
docker run --rm -it mini-shell:v2
```

Inside the container enter `cd /tmp`, `pwd`, `whoami`, then `exit`. For a
native Windows check, run `uv run --locked mini-shell`, enter `cd "C:\Program Files"`
on a machine with that directory, then `pwd` and `python -c "import os; print(os.getcwd())"`.
Both paths should agree. Use `exit` to return to the original terminal.

The [CI workflow](../.github/workflows/test.yml) runs the tests, type and lint
checks and the wheel check on Windows, macOS and Ubuntu, and builds and checks
the Docker images.
On Windows, pytest skips POSIX terminal and executable-bit checks. Use `pytest -rs`
to see the reasons for skips.

See [session tests](../tests/test_commands.py), [CLI tests](../tests/test_cli.py)
and the [wheel check](../scripts/check_wheel.py) for the exact assertions.
