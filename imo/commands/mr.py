import shlex
import sys
import urllib.error
import urllib.parse

from imo.gitlab import ensure_https, env_token, get_gitlab_project, gitlab_error_text, gitlab_request, load_token
from imo.utils import TRACKER_URL, get_current_branch, parse_branch, run, run_capture


DEFAULT_MR_TARGETS = ["main", "stage"]


def remote_branch_exists(remote, branch):
    result = run_capture(["git", "ls-remote", "--exit-code", "--heads", remote, branch])
    return result.returncode == 0


def mr(args):
    branch = get_current_branch()
    match = parse_branch(branch)
    task_id = match.group("id")

    targets = list(dict.fromkeys(args.branch or DEFAULT_MR_TARGETS))

    if branch in targets:
        sys.exit(f"Ошибка: текущая ветка {branch} совпадает с одной из целевых.")

    title = args.title or branch
    description = f"{TRACKER_URL}/{task_id}"
    base_url, project_path = get_gitlab_project(args.remote)
    api_url = f"{base_url}/api/v4/projects/{urllib.parse.quote(project_path, safe='')}"

    if args.dry_run:
        print(f"Проект: {base_url}/{project_path}")
        print(f"Ветка: {branch}")
        print(f"Заголовок: {title}")
        print(f"Описание: {description}")

        if args.push:
            print(f"\ngit push -u {args.remote} {branch}")

        for target in targets:
            print(f"\nPOST {api_url}/merge_requests  ({branch} -> {target})")

        return 0

    ensure_https(base_url)
    token = load_token(base_url)

    if not token:
        print(
            f"\nОшибка: нет сохранённого токена для {base_url}. Выполните: imo login --host {base_url}\n"
            "Если окружение не поддерживает системное хранилище данных, задайте переменные окружения GITLAB_TOKEN и GITLAB_URL."
        )
        return 1

    if args.push:
        command = ["git", "push", "-u", args.remote, branch]
        print(f"\n> {shlex.join(command)}")
        result = run(command)

        if result != 0:
            print(f"\nОшибка: push завершился с кодом {result}.")
            return result

    elif not remote_branch_exists(args.remote, branch):
        print(f"\nОшибка: ветки {branch} нет в {args.remote}. Запушьте её или добавьте флаг -p.")
        return 1

    links = []
    failed = False

    for target in targets:
        print(f"\n> MR {branch} -> {target}")

        try:
            status, payload = gitlab_request("POST", f"{api_url}/merge_requests", token, {
                "source_branch": branch,
                "target_branch": target,
                "title": title,
                "description": description,
            })
        except (urllib.error.URLError, OSError) as e:
            print(f"Ошибка: не удалось подключиться к {base_url}: {e}")
            return 1

        if status == 201:
            print("Создан.")
            links.append((target, payload["web_url"]))
            continue

        if status == 401:
            if env_token():
                print("Ошибка: GitLab отклонил токен из GITLAB_TOKEN (истёк или отозван).")
            else:
                print(f"Ошибка: GitLab отклонил токен (истёк или отозван). Выполните: imo login --host {base_url}")

            return 1

        if status == 409:
            # MR между этими ветками уже открыт — находим его и показываем ссылку
            query = urllib.parse.urlencode({
                "source_branch": branch,
                "target_branch": target,
                "state": "opened",
            })
            _, existing = gitlab_request("GET", f"{api_url}/merge_requests?{query}", token)

            if isinstance(existing, list) and existing:
                print("Уже существует.")
                links.append((target, existing[0]["web_url"]))
                continue

        print(f"Ошибка ({status}): {gitlab_error_text(payload)}")
        failed = True

    if links:
        print("\nМРы:")

        for target, url in links:
            print(f"  {target}: {url}")

        print(f"\nЗадача: {description}")

    return 1 if failed else 0


def register(subparsers):
    mr_parser = subparsers.add_parser(
        "mr",
        allow_abbrev=False,
        help="Создать merge requests в GitLab из текущей ветки (по умолчанию в main и stage)"
    )
    mr_parser.set_defaults(func=mr, needs_git=True)
    mr_parser.add_argument(
        "-b",
        "--branch",
        action="append",
        metavar="BRANCH",
        help="Целевая ветка, можно указать несколько раз (по умолчанию: main и stage)"
    )
    mr_parser.add_argument(
        "-t",
        "--title",
        help="Заголовок MR (по умолчанию — название ветки)"
    )
    mr_parser.add_argument(
        "-p",
        "--push",
        action="store_true",
        help="Выполнить git push -u перед созданием MR"
    )
    mr_parser.add_argument(
        "--remote",
        default="origin",
        help="Remote с GitLab-проектом (по умолчанию origin)"
    )
    mr_parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Показать, какие MR будут созданы, без обращения к GitLab"
    )
