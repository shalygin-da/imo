from imo.utils import TRACKER_URL, get_current_branch, parse_branch


def task(args):
    match = parse_branch(get_current_branch())
    print(f"{TRACKER_URL}/{match.group('id')}/")
    return 0


def register(subparsers):
    task_parser = subparsers.add_parser(
        "task",
        allow_abbrev=False,
        help="Вывести ссылку на задачу в Яндекс Трекере по названию текущей ветки"
    )
    task_parser.set_defaults(func=task, needs_git=True)
