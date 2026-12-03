import datetime
import getpass
import os
import sys
import urllib.error

from imo.gitlab import (
    default_base_url,
    delete_token,
    ensure_https,
    gitlab_error_text,
    gitlab_request,
    normalize_base_url,
    save_token,
)


REQUIRED_SCOPE = "api"
FORBIDDEN_SCOPES = {"sudo", "admin_mode"}
MAX_RECOMMENDED_DAYS = 90


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return ""


def read_token():
    if sys.stdin.isatty():
        try:
            return getpass.getpass("Токен: ").strip()
        except EOFError:
            return ""

    # Git Bash (mintty) и перенаправленный ввод: getpass здесь не может скрыть символы
    print("Токен (ввод не скрывается): ", end="", flush=True)
    token = sys.stdin.readline().strip()

    if os.environ.get("MSYSTEM"):
        # Git Bash: стираем строку с введённым токеном с экрана
        print("\033[1A\033[2KТокен: [скрыт]", flush=True)

    return token


def check_token_policy(base_url, token):
    """Проверяет срок действия и scope токена. True, если токен можно сохранить."""
    status, info = gitlab_request("GET", f"{base_url}/api/v4/personal_access_tokens/self", token)

    if status != 200:
        print(f"\nПредупреждение: не удалось проверить срок действия и scope токена ({status}). Убедитесь в них сами.")
        return True

    scopes = set(info.get("scopes") or [])
    forbidden = scopes & FORBIDDEN_SCOPES

    if forbidden:
        print(f"\nОшибка: у токена опасные scope: {', '.join(sorted(forbidden))}. Создайте токен только со scope '{REQUIRED_SCOPE}'.")
        return False

    if REQUIRED_SCOPE not in scopes:
        print(f"\nОшибка: у токена нет scope '{REQUIRED_SCOPE}', без него imo mr не сможет создавать MR.")
        return False

    extra = scopes - {REQUIRED_SCOPE}

    if extra:
        print(f"\nПредупреждение: лишние scope: {', '.join(sorted(extra))}. Для imo mr достаточно '{REQUIRED_SCOPE}'.")

    expires_at = info.get("expires_at")

    if not expires_at:
        print("\nОшибка: у токена нет срока действия. Создайте токен с датой истечения.")
        return False

    days = (datetime.date.fromisoformat(expires_at[:10]) - datetime.date.today()).days

    if days > MAX_RECOMMENDED_DAYS:
        print(f"\nПредупреждение: токен действует ещё {days} дн. Рекомендуем срок не больше {MAX_RECOMMENDED_DAYS} дней.")

    return True


def resolve_base_url(args):
    if args.host:
        return normalize_base_url(args.host)

    return default_base_url() or normalize_base_url(ask("Адрес GitLab (например, https://gitlab.example.com): "))


def login(args):
    base_url = resolve_base_url(args)

    if not base_url:
        print("\nОшибка: не указан адрес GitLab.")
        return 1

    ensure_https(base_url)
    print(f"GitLab: {base_url}")
    print(
        "\nСоздайте Personal Access Token со scope 'api' и сроком действия:\n"
        f"  {base_url}/-/user_settings/personal_access_tokens?name=imo&scopes=api\n"
    )

    token = read_token()

    if not token:
        print("\nОшибка: токен не введён.")
        return 1

    try:
        status, payload = gitlab_request("GET", f"{base_url}/api/v4/user", token)
    except (urllib.error.URLError, OSError) as e:
        print(f"\nОшибка: не удалось подключиться к {base_url}: {e}")
        return 1

    if status == 401:
        print("\nОшибка: GitLab отклонил токен. Проверьте, что он скопирован целиком и не истёк.")
        return 1

    if status != 200:
        print(f"\nОшибка ({status}): {gitlab_error_text(payload)}")
        return 1

    try:
        if not check_token_policy(base_url, token):
            return 1
    except (urllib.error.URLError, OSError) as e:
        print(f"\nОшибка: не удалось подключиться к {base_url}: {e}")
        return 1

    save_token(base_url, token)
    print(f"\nВы вошли как @{payload.get('username', '?')}. Токен сохранён в системном хранилище учётных данных.")
    return 0


def logout(args):
    base_url = resolve_base_url(args)

    if not base_url:
        print("\nОшибка: не указан адрес GitLab.")
        return 1

    if not delete_token(base_url):
        print(f"Сохранённого токена для {base_url} нет.")
        return 0

    print(f"Токен для {base_url} удалён с этого компьютера.")
    print(f"Чтобы он перестал действовать, отзовите его в GitLab: {base_url}/-/user_settings/personal_access_tokens")
    return 0


def register(subparsers):
    host_help = "Адрес GitLab (по умолчанию — GITLAB_URL или хост remote origin)"

    login_parser = subparsers.add_parser(
        "login",
        allow_abbrev=False,
        help="Сохранить токен GitLab для imo mr в системном хранилище учётных данных"
    )
    login_parser.set_defaults(func=login)
    login_parser.add_argument("--host", help=host_help)

    logout_parser = subparsers.add_parser(
        "logout",
        allow_abbrev=False,
        help="Удалить сохранённый токен GitLab"
    )
    logout_parser.set_defaults(func=logout)
    logout_parser.add_argument("--host", help=host_help)
