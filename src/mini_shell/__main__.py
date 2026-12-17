import sys

import click

from .commands import Session


@click.command()
def main() -> None:
    """Run programs on PATH, or enter cd [directory], pwd or exit.

    Quote arguments containing spaces. Ctrl-C cancels a line. Use exit to quit.
    """
    session = Session()
    prompt = "mini> " if sys.stdin.isatty() else ""
    while True:
        try:
            result = session.execute(input(prompt))
        except EOFError:
            break
        except KeyboardInterrupt:
            click.echo(err=True)
            session.status = 130
            continue
        if result.error:
            click.echo(result.error, err=True)
        if result.output:
            click.echo(result.output)
        if result.stop:
            break
    raise SystemExit(session.status)


if __name__ == "__main__":
    main()
