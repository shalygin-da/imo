import argparse
import shlex
import subprocess
import sys
import os
import re
import shutil


def run(command):
    return subprocess.run(command).returncode


def run_capture(command):
    return subprocess.run(
        command,
        capture_output=True,
        encoding="utf-8",
        errors="replace"
    )


def get_current_branch():
    result = run_capture(["git", "branch", "--show-current"])

    if result.returncode != 0:
        error = result.stderr.strip() or "Git завершился с ошибкой."
        sys.exit(f"Ошибка: не удалось определить текущую ветку Git: {error}")

    branch = result.stdout.strip()

    if not branch:
        sys.exit("Ошибка: HEAD отсоединён (detached HEAD). Переключитесь на ветку перед выполнением команды.")

    return branch


def push():
    print("\n> git push")
    result = run(["git", "push"])

    if result != 0:
        print(f"\nОшибка: push завершился с кодом {result}.")
        return result

    print("\nPush успешно выполнен!")
    return 0


def commit(args):
    branch = get_current_branch()

    match = re.fullmatch(
        r"(?P<type>[^/]+)/(?P<name>.+)-(?P<id>[A-Za-z][A-Za-z0-9]*-\d+)",
        branch
    )

    if not match:
        sys.exit("Ошибка: неверный формат ветки. Ожидается [тип ветки]/[название ветки]-[проект]-[номер], например: feat/test-AIOI-0000")

    branch_type = args.type or match.group("type")
    branch_id = match.group("id")

    if args.file:
        prefix = f"{branch_type}({args.file}-{branch_id}): "
    else:
        prefix = f"{branch_type}(-{branch_id}): "

    final_message = prefix + args.message
    command = ["git", "commit", "-m", final_message, *args.git_args]

    if args.all:
        command.insert(2, "-a")

    if args.dry_run:
        print(shlex.join(command))

        if args.push:
            print("git push")
        return 0

    print(f"\n> {shlex.join(command)}")
    result = run(command)

    if result != 0:
        return result

    print(f"\nИзменения закоммичены с сообщением: {final_message}")

    if args.push:
        return push()

    return 0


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

        confirmation = input("\nПродолжить слияние? [y/n]: ").strip().lower()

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


def ci(args):
    if not os.path.isfile("package-lock.json"):
        print("\nОшибка: package-lock.json не найден в текущей папке. npm ci требует lock-файл, зависимости не тронуты.")
        return 1

    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")

    if npm is None:
        print("\nОшибка: npm не найден. Убедитесь, что Node.js установлен и добавлен в PATH.")
        return 1

    directories = [".nuxt", "node_modules"]

    for directory in directories:
        print(f"\n> Удаление {directory}")

        try:
            if os.path.islink(directory):
                os.remove(directory)
            elif os.path.isdir(directory):
                shutil.rmtree(directory)
            elif os.path.exists(directory):
                os.remove(directory)

        except OSError as e:
            print(f"\nОшибка: не удалось удалить '{directory}': {e}")
            return 1

    print("\n> npm ci")

    result = subprocess.run([npm, "ci"])

    if result.returncode != 0:
        print(f"\nОшибка: npm ci завершился с кодом {result.returncode}.")
        return result.returncode

    print("\nЧистая установка успешно завершена!")
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Кастомные git-команды для работы с проектами idaproject.",
        allow_abbrev=False
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    commit_parser = subparsers.add_parser(
        "commit",
        allow_abbrev=False,
        help="Создать коммит по стандартам idaproject. Ветка должна быть в формате [type]/[branch name]-[PROJECT]-[NUMBER], например fix/test-changes-PROJECT-1234"
    )
    commit_parser.set_defaults(func=commit)
    commit_parser.add_argument(
        "-m",
        "--message",
        required=True,
        help="Указать сообщение коммита"
    )
    commit_parser.add_argument(
        "-f",
        "--file",
        help="Указать измененный файл"
    )
    commit_parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Записать результирующие команды в консоль вместо запуска программы"
    )
    commit_parser.add_argument(
        "-p",
        "--push",
        action="store_true",
        help="Пролить ветку после успешного коммита"
    )
    commit_parser.add_argument(
        "-t",
        "--type",
        help="Перезаписать тип коммита (напр. feat -> fix)"
    )
    commit_parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Добавить все измененные файлы в коммит (git commit -a), можно писать -am"
    )

    merge_parser = subparsers.add_parser(
        "merge",
        allow_abbrev=False,
        help="Переключиться на целевую ветку, стянуть источник, влить текущую ветку"
    )
    merge_parser.set_defaults(func=merge)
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

    subparsers.add_parser(
        "ci",
        allow_abbrev=False,
        help="Переустановить зависимости в проекте"
    ).set_defaults(func=ci)

    args, extra_args = parser.parse_known_args()

    if args.command == "commit":
        # Неизвестные флаги (напр. --amend, --no-verify, -- path) передаются в git commit как есть
        args.git_args = extra_args
    elif extra_args:
        parser.error(f"нераспознанные аргументы: {' '.join(extra_args)}")

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
