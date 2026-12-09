import os
import re
import shutil
import stat
import subprocess
import sys


TRACKER_URL = "https://tracker.yandex.ru"


def ensure_executable(name):
    if shutil.which(name) is None:
        sys.exit(f"Ошибка: {name} не найден. Убедитесь, что он установлен и добавлен в PATH.")


def run(command):
    # Сбрасываем буфер, чтобы наш вывод не перемешивался с выводом дочернего процесса
    sys.stdout.flush()
    sys.stderr.flush()
    return subprocess.run(command).returncode


def run_capture(command):
    return subprocess.run(
        command,
        capture_output=True,
        encoding="utf-8",
        errors="replace"
    )


def remove_readonly(func, path, _exc_info):
    # На Windows shutil.rmtree не удаляет файлы с атрибутом «только чтение»
    os.chmod(path, stat.S_IWRITE)
    func(path)


def get_current_branch():
    result = run_capture(["git", "branch", "--show-current"])

    if result.returncode != 0:
        error = result.stderr.strip() or "Git завершился с ошибкой."
        sys.exit(f"Ошибка: не удалось определить текущую ветку Git: {error}")

    branch = result.stdout.strip()

    if not branch:
        sys.exit("Ошибка: HEAD отсоединён (detached HEAD). Переключитесь на ветку перед выполнением команды.")

    return branch


def parse_branch(branch):
    match = re.fullmatch(
        r"(?P<type>[^/]+)/(?P<name>.+)-(?P<id>[A-Za-z][A-Za-z0-9]*-\d+)",
        branch
    )

    if not match:
        sys.exit("Ошибка: неверный формат ветки. Ожидается [тип ветки]/[название ветки]-[проект]-[номер], например: feat/test-AIOI-0000")

    return match


def push():
    print("\n> git push")
    result = run(["git", "push"])

    if result != 0:
        print(f"\nОшибка: push завершился с кодом {result}.")
        return result

    print("\nPush успешно выполнен!")
    return 0
