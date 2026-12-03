import shlex
import sys

from imo.utils import get_current_branch, push, run, run_capture


def merge(args):
    current_branch = get_current_branch()
    target_branch = args.branch

    if current_branch == target_branch:
        sys.exit("Ошибка: текущая и целевая ветки совпадают.")

    commands = [
        ["git", "checkout", target_branch]
    ]

    if not args.skip_pull:
        commands.append(["git", "pull"])

    commands.append(["git", "merge", current_branch])

    return_branch = None

    if args.return_branch is not None:
        return_branch = args.return_branch or current_branch

    return_command = None

    if return_branch and return_branch != target_branch:
        return_command = ["git", "checkout", return_branch]

    if args.dry_run:
        print(f"Текущая ветка: {current_branch}")
        print(f"Целевая ветка: {target_branch}")
        print("\nКоманды для выполнения:")

        for command in commands:
            print(shlex.join(command))

        if args.push:
            print("git push")

        if return_command:
            print(shlex.join(return_command))

        return 0

    status = run_capture(["git", "status", "--porcelain"])

    if status.returncode != 0:
        error = status.stderr.strip() or "Не удалось проверить рабочую директорию."
        print(f"\nОшибка: не удалось проверить наличие незакоммиченных изменений: {error}")
        return status.returncode

    if status.stdout.strip():
        print(
            "\nВнимание: есть незакоммиченные изменения. "
            "При переключении веток они могут перенестись, либо переключение завершится ошибкой. "
            "Рекомендуется закоммитить их или убрать в stash перед продолжением."
        )

        try:
            confirmation = input("\nПродолжить слияние? [y/n]: ").strip().lower()
        except EOFError:
            confirmation = ""

        if confirmation not in ("y", "yes", "д", "да"):
            print("\nСлияние отменено.")
            return 0

    for command in commands:
        print(f"\n> {shlex.join(command)}")

        result = run(command)

        if result != 0:
            print(f"\nОшибка: команда завершилась с кодом {result}. Выполнение остановлено.")
            return result

    print("\nСлияние успешно выполнено!")

    if args.push:
        result = push()

        if result != 0:
            return result

    if return_command:
        print(f"\n> {shlex.join(return_command)}")

        result = run(return_command)

        if result != 0:
            print(f"\nОшибка: не удалось вернуться на ветку {return_branch} (код {result}).")
            return result

        print(f"\nВозврат на ветку {return_branch} выполнен.")

    return 0


def register(subparsers):
    merge_parser = subparsers.add_parser(
        "merge",
        allow_abbrev=False,
        help="Переключиться на целевую ветку, стянуть источник, влить текущую ветку"
    )
    merge_parser.set_defaults(func=merge, needs_git=True)
    merge_parser.add_argument(
        "-b",
        "--branch",
        required=True,
        help="Указать целевую ветку"
    )
    merge_parser.add_argument(
        "-s",
        "--skip-pull",
        action="store_true",
        help="Не стягивать изменения с репозитория"
    )
    merge_parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Записать результирующие команды в консоль вместо запуска программы"
    )
    merge_parser.add_argument(
        "-p",
        "--push",
        action="store_true",
        help="Пролить ветку после успешного слияния"
    )
    merge_parser.add_argument(
        "-r",
        "--return",
        dest="return_branch",
        nargs="?",
        const="",
        default=None,
        metavar="BRANCH",
        help="После успешного выполнения всех команд вернуться на исходную ветку (или на указанную, напр. -r main)"
    )
