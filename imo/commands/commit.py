import shlex
import sys

from imo.utils import get_current_branch, parse_branch, push, run


def commit(args):
    if not args.message.strip():
        sys.exit("Ошибка: сообщение коммита не может быть пустым.")

    match = parse_branch(get_current_branch())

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


def register(subparsers):
    commit_parser = subparsers.add_parser(
        "commit",
        allow_abbrev=False,
        help="Создать коммит по стандартам idaproject. Ветка должна быть в формате [type]/[branch name]-[PROJECT]-[NUMBER], например fix/test-changes-PROJECT-1234"
    )
    commit_parser.set_defaults(func=commit, needs_git=True, pass_extra_args=True)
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
