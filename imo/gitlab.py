import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request

from imo.utils import run_capture


KEYRING_SERVICE = "imo"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # urllib пересылает PRIVATE-TOKEN при редиректе, даже на другой хост, поэтому редиректы запрещены
    def redirect_request(self, *args, **kwargs):
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def normalize_base_url(url):
    url = url.strip().rstrip("/")

    if url and not re.match(r"https?://", url, re.IGNORECASE):
        url = f"https://{url}"

    return url


def parse_remote_url(url):
    # https://host/group/project.git, ssh://git@host:2222/group/project.git, git@host:group/project.git
    match = (
        re.fullmatch(r"(?:https?|ssh)://(?:[^@/]+@)?(?P<host>[^/:]+)(?::\d+)?/(?P<path>.+?)(?:\.git)?/?", url)
        or re.fullmatch(r"(?:[^@/]+@)?(?P<host>[^/:]+):(?P<path>.+?)(?:\.git)?/?", url)
    )

    return (match.group("host"), match.group("path")) if match else None


def ensure_https(base_url):
    if not base_url.lower().startswith("https://"):
        sys.exit(f"Ошибка: адрес GitLab {base_url} не использует HTTPS. Токен передаётся только по HTTPS.")


def env_base_url():
    return normalize_base_url(os.environ.get("GITLAB_URL", ""))


def default_base_url(remote="origin"):
    """Адрес GitLab из GITLAB_URL или remote; None, если определить не удалось."""
    base_url = env_base_url()

    if base_url:
        return base_url

    if shutil.which("git") is None:
        return None

    result = run_capture(["git", "remote", "get-url", remote])

    if result.returncode != 0:
        return None

    parsed = parse_remote_url(result.stdout.strip())
    return f"https://{parsed[0]}" if parsed else None


def get_gitlab_project(remote):
    result = run_capture(["git", "remote", "get-url", remote])

    if result.returncode != 0:
        error = result.stderr.strip() or "Git завершился с ошибкой."
        sys.exit(f"Ошибка: не удалось получить адрес remote '{remote}': {error}")

    url = result.stdout.strip()
    parsed = parse_remote_url(url)

    if not parsed:
        sys.exit(f"Ошибка: не удалось разобрать адрес remote '{remote}': {url}")

    host, path = parsed
    return env_base_url() or f"https://{host}", path


def gitlab_request(method, url, token, data=None):
    # Последний рубеж: команды проверяют адрес через ensure_https раньше
    if not url.lower().startswith("https://"):
        raise ValueError(f"токен не отправляется по незащищённому адресу: {url}")

    body =json.dumps(data).encode("utf-8") if data is not None else None
    request = urllib.request.Request(url, data=body, method=method)
    request.add_header("PRIVATE-TOKEN", token)

    if body is not None:
        request.add_header("Content-Type", "application/json")

    try:
        with _opener.open(request, timeout=30) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if 300 <= e.code < 400:
            location = e.headers.get("Location", "?")
            return e.code, {
                "message": f"сервер перенаправил запрос на {location}. Проверьте адрес GitLab (GITLAB_URL)."
            }

        try:
            payload = json.loads(e.read().decode("utf-8"))
        except ValueError:
            payload = {}

        return e.code, payload


def gitlab_error_text(payload):
    message = payload.get("message") or payload.get("error") or payload

    if isinstance(message, list):
        message = "; ".join(str(m) for m in message)

    return str(message)


def _keyring_failure(e):
    sys.exit(
        f"Ошибка: системное хранилище учётных данных недоступно: {e}\n"
        "На Linux нужен Secret Service (GNOME Keyring или KWallet). В WSL, по SSH и в CI его обычно нет.\n"
        "Передайте токен через переменные окружения GITLAB_TOKEN и GITLAB_URL."
    )


def env_token():
    return os.environ.get("GITLAB_TOKEN", "").strip()


def load_token(base_url):
    token = env_token()

    if token:
        # Токен из окружения не привязан к хосту, поэтому отправляем его только на явно заданный GITLAB_URL,
        # иначе в чужом репозитории (например, на GitHub) он ушёл бы на хост из remote
        if not env_base_url():
            sys.exit("Ошибка: задан GITLAB_TOKEN, но не задан GITLAB_URL. Укажите адрес GitLab, для которого выдан токен.")

        if base_url != env_base_url():
            sys.exit(f"Ошибка: GITLAB_TOKEN выдан для {env_base_url()}, а запрос идёт на {base_url}.")

        return token

    import keyring
    from keyring.errors import KeyringError

    try:
        return keyring.get_password(KEYRING_SERVICE, base_url)
    except KeyringError as e:
        _keyring_failure(e)


def save_token(base_url, token):
    import keyring
    from keyring.errors import KeyringError

    try:
        keyring.set_password(KEYRING_SERVICE, base_url, token)
    except KeyringError as e:
        _keyring_failure(e)


def delete_token(base_url):
    """True, если токен был и удалён; False, если его не было."""
    import keyring
    from keyring.errors import KeyringError, PasswordDeleteError

    try:
        keyring.delete_password(KEYRING_SERVICE, base_url)
    except PasswordDeleteError:
        return False
    except KeyringError as e:
        _keyring_failure(e)

    return True
