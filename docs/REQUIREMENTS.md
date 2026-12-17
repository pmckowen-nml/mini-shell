# Requirements

## Scope

An interactive shell that runs any program on the current `PATH` and provides
three built-ins: `cd`, `pwd` and `exit`.

## Behavior

- Read one command per line. Show the `mini> ` prompt only on a terminal.
- Split each line into words once, honouring single and double quotes.
- Run `cd`, `pwd` and `exit` inside the shell; look up anything else on `PATH`
  and wait for it to finish.
- Report errors on stderr and accept the next line. A failed `cd` keeps the
  previous directory.
- Leave with the last command's status on `exit` or end of input.

## State

Each session holds its working directory and the last status in memory. The shell
keeps no history and writes no files. Changing directory never changes the
working directory of the Python process itself, so several sessions can coexist.

## Platforms

Python 3.12 or later on Windows, macOS and Linux, plus a Linux container.
Native path separators are preserved. Instructions must work without Make.

## Out of scope

Pipelines, redirection, globbing, variable expansion, command substitution and
background jobs.
