# Installation and packaging

Run these commands from the repository root.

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
sudo /opt/mini-shell/bin/python -m pip install --upgrade dist/mini_shell-0.2.1-py3-none-any.whl
sudo mkdir -p /usr/local/bin
sudo ln -s /opt/mini-shell/bin/mini-shell /usr/local/bin/mini-shell
```

For updates repeat the pip command with the new wheel. To uninstall, remove
the symlink you created and run `sudo /opt/mini-shell/bin/python -m pip uninstall mini-shell`.

**All users on Windows:** in an elevated PowerShell with Python installed for
all users, create a shared environment under Program Files:

```powershell
py -3.12 -m venv 'C:\Program Files\MiniShell'
& 'C:\Program Files\MiniShell\Scripts\python.exe' -m pip install --upgrade .\dist\mini_shell-0.2.1-py3-none-any.whl
```

Add `C:\Program Files\MiniShell\Scripts` to the system `Path` in **Environment
Variables**, then open a new terminal. Repeat the install command with a newer
wheel to update. To remove, run the same interpreter with `-m pip uninstall mini-shell`
and remove the Path entry. Verify either system installation with `mini-shell --help`.
