# Shell contract

## Actions
Read one command per line, prompting only on a terminal. Split quoted words
once. Dispatch `cd`, `pwd`, `exit` before searching the current PATH. Wait for
each foreground program. Report errors and accept the next line. Verify both
the prompt and a program created in a temporary PATH via `make check`.

## Data model & storage
One in-memory session owns its physical directory and last status. A command
returns a status, optional text and a stop flag. No history or persistent data.
After a failed change the previous directory must still work. Test a directory
round trip and verify the host cwd stays fixed. Child side effects belong to
the invoked program and cannot generally be reversed.

## Portability
Python 3.12+ on Windows, macOS and Linux. Preserve native path separators,
test a PATH executable after cd, and verify an installed wheel in isolation.
Document native and Linux-container instructions without requiring Make.
Keep per-user installs separate from administrator-managed installations.
