import argparse
import sys

from imo.commands import auth, ci, commit, merge, mr, task
from imo.utils import ensure_executable

COMMANDS = [commit, merge, mr, task, auth, ci]


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="imo",
        description="Кастомные git-команды для работы с проектами idaproject.",
        allow_abbrev=False
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in COMMANDS:
        command.register(subparsers)

    args, extra_args = parser.parse_known_args()

    if getattr(args, "pass_extra_args", False):
        # Неизвестные флаги (напр. --amend, --no-verify, -- path) передаются в команду как есть
        args.git_args = extra_args
    elif extra_args:
        parser.error(f"нераспознанные аргументы: {' '.join(extra_args)}")

    if getattr(args, "needs_git", False):
        ensure_executable("git")

    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\nПрервано пользователем.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
