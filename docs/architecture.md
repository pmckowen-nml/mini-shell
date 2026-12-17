# Design decisions

`__main__.py` reads lines and renders results. `Session.execute` parses a line
once with `split_command`, dispatches it, and records the status. A `Result`
describes what the caller should display and whether it should stop. No built-in
prints or terminates the process.

## What informed this design?

This version started with one question: **Where would a contributor look to add
a command?** The answer is a single table, `_COMMANDS`, that maps each built-in
name to its handler. There's one important difference from a typical command
table: a name missing from it may still be a perfectly valid program on `PATH`.

A second principle is to keep returning data separate from presenting it. A failed
`cd` illustrates the split: [the handler](../src/mini_shell/commands.py) returns
an error and preserves the directory. [The CLI](../src/mini_shell/__main__.py)
writes the diagnostic to stderr and prompts again. The [session tests](../tests/test_commands.py)
check the directory; the [executable tests](../tests/test_cli.py) check what the
user sees.

## Why a table?

All built-ins accept the session and the words after the command. `_COMMANDS`
maps names directly to these functions. An unknown name is a normal request to
run an external program, so the startup parser never sees the child's flags.
`subprocess.run` receives the argument list directly and inherits standard streams.

## How does command lookup differ across platforms?

On macOS and Linux, `shlex.split` handles quoting and backslash escapes.
The OS searches `PATH` when the child starts. On Windows, a configured
`shlex` lexer preserves literal backslashes, so `cd "C:\Program Files"`
keeps its directory separator. This is mini-shell's quoting convention;
it does not implement the full syntax of PowerShell or `cmd.exe`.

On Windows, passing `cwd` to `subprocess.run` alone does not change the
parent's executable search directory. `_run` resolves explicit paths and
relative `PATH` entries against the session directory, then calls `shutil.which`
to find the executable before launch. This lets `cd` affect subsequent commands
without changing the parent process's directory.

## Why store a directory?

`cd` validates the resolved path before assigning `session.cwd`. Each child gets
that path as both its `cwd` and `PWD`. Two sessions in the same interpreter can
therefore navigate independently. A pathname can become stale if another process
renames the directory. An absolute `cd` restores a valid session. A shell that
must follow renamed directories could instead use the OS working directory in
a dedicated process per session.

## Extending the shell

Start with a behavior test. For a new built-in, write a handler alongside `_pwd`,
register its name once, and document its arguments and errors. The prompt and
external execution path stay unchanged. Split handlers into modules if they grow
independent dependencies.
