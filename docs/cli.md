# Using mini-shell

Run `mini-shell --help` after installation. The prompt appears on a terminal
only. Each line contains one executable name or path followed by arguments.
Built-in names win over executables. Use `/bin/pwd` to select an external program.

| Input | Behavior |
| --- | --- |
| `cd` | Change to your home directory. |
| `cd "my folder"` | Resolve a relative or absolute directory, including `~`. A failed change preserves the prior directory. |
| `pwd` | Show the session's resolved path. |
| `exit` or EOF (Ctrl-D on Unix, Ctrl-Z then Enter on Windows) | Leave with the last status, initially zero. |
| Ctrl-C | Cancel the current line. |
| `python -V` | Find Python on PATH and wait for it to finish. |

Single or double quotes group arguments. Backslashes escape on Unix and are literal on Windows. Empty quoted
arguments are preserved. The shell does not implement pipelines, redirection,
globbing, variable expansion or background jobs. Programs inherit the terminal.

Test without a prompt from a parent shell:

```sh
printf 'cd /\npwd\nexit\n' | uv run --locked mini-shell
```

Expect `/` and status zero. Diagnostics go to stderr. Status 1 indicates a
directory error, 2 a syntax or usage error, 126 a launch failure, 127 a missing
program. Other child statuses pass through; signal termination yields 128 plus
the signal number. Blank lines preserve status.
