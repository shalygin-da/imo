import os
import shutil

from imo.utils import remove_readonly, run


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
                shutil.rmtree(directory, onerror=remove_readonly)
            elif os.path.exists(directory):
                os.remove(directory)

        except OSError as e:
            print(f"\nОшибка: не удалось удалить '{directory}': {e}")
            return 1

    print("\n> npm ci")

    result = run([npm, "ci"])

    if result != 0:
        print(f"\nОшибка: npm ci завершился с кодом {result}.")
        return result

    print("\nЧистая установка успешно завершена!")
    return 0


def register(subparsers):
    subparsers.add_parser(
        "ci",
        allow_abbrev=False,
        help="Переустановить зависимости в проекте"
    ).set_defaults(func=ci)
