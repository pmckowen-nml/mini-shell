# Development

`make install` prepares the locked environment. `make help` lists targets.
Run `make check` before sharing. `make build` puts the wheel and source archive
in `dist/`. Use `make docker-test` to exercise an installed package, including
the pseudo-terminal test. `make docker-build` produces `mini-shell:v2`.

`uv run --locked pytest tests/test_commands.py` checks session behavior.
`uv run --locked pytest tests/test_cli.py` exercises the executable, including
PATH, quoting, process status and an interactive prompt. To check another build,
set `MINI_SHELL_BIN` to its absolute executable path. The prompt test reads each
response before sending the next line because a closing terminal can discard output.

## Make targets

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
