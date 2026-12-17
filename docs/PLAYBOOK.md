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
