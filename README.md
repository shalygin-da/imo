# IdaMacrO - макро-команды для работы с проектами idaproject.

## Содержание

- [Требования](#требования)
- [Установка](#установка)
    - [1. Установите pipx](#1-установите-pipx)
    - [2. Установите imo](#2-установите-imo)
    - [Обновление и удаление](#обновление-и-удаление)
    - [`imo: command not found` / `pipx: command not found`](#imo-command-not-found--pipx-command-not-found)
- [Команды](#команды)
    - [`imo commit`](#imo-commit)
    - [`imo merge`](#imo-merge)
    - [`imo mr`](#imo-mr)
    - [`imo task`](#imo-task)
    - [`imo login` / `imo logout`](#imo-login--imo-logout)
    - [`imo ci`](#imo-ci)
- [Примечание о `--dry-run`](#примечание-о---dry-run)
- [Разработка](#разработка)
    - [Как добавить команду](#как-добавить-команду)

## Требования

- Python 3.8+
- [Git](https://git-scm.com/) — нужен для установки из репозитория и всех команд `imo`.
- [Node.js](https://nodejs.org/) с npm — только для `imo ci`.
- [pipx](https://pipx.pypa.io/)

## Установка

### 1. Установите pipx

**Windows** (PowerShell, cmd или Git Bash):

```bash
python -m pip install --user pipx
python -m pipx ensurepath
```

или py `py -m pip install --user pipx`

**macOS:**

```bash
brew install pipx
pipx ensurepath
```

**Linux:**

```bash
sudo apt install pipx      # Ubuntu / Debian
sudo dnf install pipx      # Fedora
pipx ensurepath
```

На других дистрибутивах можно использовать `python3 -m pip install --user pipx`.

`ensurepath` добавляет папку с командами pipx (`~/.local/bin`, на Windows — `%USERPROFILE%\.local\bin`) в PATH. Новый PATH видят только **заново запущенные** программы: закройте и откройте терминал, а если работаете во встроенном терминале VS Code — перезапустите VS Code целиком.

### 2. Установите imo

Из репозитория:

```bash
pipx install git+https://github.com/shalygin-da/imo
```

Или из локальной копии:

```bash
git clone https://github.com/shalygin-da/imo
cd imo
pipx install .
```

Проверка:

```bash
imo --help
```

### Обновление и удаление

```bash
pipx upgrade imo
pipx uninstall imo
```

### `imo: command not found` / `pipx: command not found`

1. Перезапустите терминал или VS Code целиком.
2. Если не помогло, добавьте папку в PATH вручную.

    **Bash (Linux, Git Bash на Windows):**

    ```bash
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    source ~/.bashrc
    ```

    **Zsh (оболочка по умолчанию в macOS):**

    ```bash
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
    source ~/.zshrc
    ```

    **PowerShell / cmd на Windows:**

    ```powershell
    [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:USERPROFILE\.local\bin", "User")
    ```

    Или через «Изменение переменных среды текущего пользователя» → `Path` → «Создать» → `%USERPROFILE%\.local\bin`. После этого перезапустите терминал.

3. Если не находится сам `pipx`, вызывайте его через Python: `python -m pipx ...` (на macOS/Linux — `python3 -m pipx ...`).

## Команды

Справка по любой команде:

```bash
imo --help
imo <command> --help
```

### `imo commit`

Создаёт Git-коммит с автоматически сформированным префиксом на основе текущей ветки.

Ветка должна называться по шаблону `[тип]/[имя]-[ПРОЕКТ]-[НОМЕР]`, например `fix/map-PROJECT-101` или `feat/test-PROJ-0000`. Часть с названием обязательна: в ветке `fix/PROJECT-101` команда завершится ошибкой «неверный формат ветки». В состоянии detached HEAD команда не сработает.

```bash
imo commit -m "fixed map"
```

Например, для ветки `fix/map-PROJECT-101` сообщение будет:

```text
fix(-PROJECT-101): fixed map
```

Флаги:

- `-m` / `--message` — сообщение коммита (**обязательный**).
- `-f` / `--file` — добавить название файла или компонента в префикс.
- `-t` / `--type` — перезаписать тип коммита (напр. feat -> fix).
- `-a` / `--all` — добавить в коммит все изменённые отслеживаемые файлы (`git commit -a`), можно писать `-am "сообщение"`.
- `-p` / `--push` — выполнить `git push` после успешного коммита.
- `-d` / `--dry-run` — показать команду и сообщение без выполнения.

Примеры для ветки `fix/map-PROJECT-101`:

```bash
imo commit -m "fixed map" -f index    # fix(index-PROJECT-101): fixed map
imo commit -m "fixed map" -t feat     # feat(-PROJECT-101): fixed map
```

Любые другие флаги передаются в `git commit` как есть, например:

```bash
imo commit -m "fixed map" --no-verify
imo commit -m "fixed map" --amend
imo commit -m "fixed map" -- src/map.vue
```

Сокращения длинных флагов не поддерживаются: пишите `--all` полностью, а не `--al`.

### `imo merge`

Переключается на целевую ветку, выполняет `git pull` и вливает в неё исходную (текущую) ветку.

```bash
imo merge -b develop
```

Эквивалент:

```bash
git checkout develop
git pull
git merge fix/map-PROJECT-101
```

Флаги:

- `-b` / `--branch` — целевая ветка (**обязательный**).
- `-s` / `--skip-pull` — пропустить `git pull`.
- `-p` / `--push` — выполнить `git push` после успешного слияния. Пушится целевая ветка (в примере — `develop`).
- `-r` / `--return [BRANCH]` — после успешного выполнения всех команд (включая `push`) вернуться на ветку. Без значения (`-r`) — на исходную ветку, со значением (`-r main`) — на указанную. Если указана целевая ветка, переключения не происходит.
- `-d` / `--dry-run` — показать последовательность команд без выполнения.

Особенности:

- Если в рабочей директории есть незакоммиченные изменения, команда предупредит об этом и спросит `Продолжить слияние? [y/n]`. Ответы `y`, `yes`, `д`, `да` продолжают слияние, любой другой — отменяет.
- Если текущая и целевая ветки совпадают, команда завершится ошибкой.
- По умолчанию после выполнения вы остаётесь на **целевой** ветке. Чтобы вернуться автоматически, используйте `-r`.
- `-r` принимает значение, поэтому не объединяйте его с другими флагами (`-rp` будет прочитан как `-r p`). Пишите `-p -r` или ставьте `-r` последним.
- Если любая из команд завершилась ошибкой (например, конфликт при слиянии), выполнение останавливается.

### `imo mr`

Создаёт в GitLab merge requests из текущей ветки — по умолчанию два: в `main` и в `stage` — и выводит ссылки на них.

```bash
imo mr
```

Для ветки `feat/test-PROJECT-1234`:

- заголовок MR — название ветки;
- описание — `https://tracker.yandex.ru/PROJECT-1234`.

```text
Merge requests:
  main: https://gitlab.example.com/group/project/-/merge_requests/42
  stage: https://gitlab.example.com/group/project/-/merge_requests/43
```

Флаги:

- `-b` / `--branch` — целевая ветка, можно указать несколько раз (`-b develop -b stage`). Заменяет ветки по умолчанию.
- `-t` / `--title` — свой заголовок MR.
- `-p` / `--push` — выполнить `git push -u origin <ветка>` перед созданием MR.
- `--remote` — remote с проектом GitLab (по умолчанию `origin`).
- `-d` / `--dry-run` — показать, что будет создано, без обращения к GitLab.

Настройка:

- Один раз выполните [`imo login`](#imo-login--imo-logout): токен GitLab сохранится в системном хранилище учётных данных. Если ваша ОС не поддерживает системное хранилище, задайте `GITLAB_TOKEN` и `GITLAB_URL` (см. [токен из переменной окружения](#токен-из-переменной-окружения)).
- Адрес GitLab и путь проекта берутся из `git remote get-url origin`. Если API доступен не по `https://<host из remote>`, задайте `GITLAB_URL`, например `GITLAB_URL=https://gitlab.example.com`.
- Токен отправляется только на тот адрес GitLab, для которого он сохранён. В репозитории с другим хостом (например, GitHub) `imo mr` завершится ошибкой и токен никуда не уйдёт.

Особенности:

- Ветка должна быть уже запушена (или используйте `-p`), иначе команда завершится ошибкой.
- Если открытый MR между этими ветками уже есть, новый не создаётся — выводится ссылка на существующий.
- Ошибка по одной целевой ветке не мешает создать MR в остальные; код выхода в этом случае — 1.
- Если токен истёк или отозван, команда предложит заново выполнить `imo login`.

### `imo task`

Выводит ссылку на задачу в Яндекс Трекере по названию текущей ветки.

```bash
imo task
```

Для ветки `fix/test-PROJ-1234`:

```text
https://tracker.yandex.ru/PROJ-1234/
```

Ветка должна соответствовать тому же шаблону, что и в [`imo commit`](#imo-commit).

### `imo login` / `imo logout`

`imo login` сохраняет токен GitLab для `imo mr` в системном хранилище учётных данных: Windows Credential Manager, macOS Keychain или Secret Service (GNOME Keyring, KWallet) на Linux. Токен хранится в зашифрованном виде и не попадает в переменные окружения, поэтому его не видят другие программы, например скрипты npm-пакетов.

```bash
imo login
```

1. Адрес GitLab берётся из `GITLAB_URL` или из `remote origin` текущего репозитория. Вне репозитория команда спросит его сама. Указать явно: `imo login --host https://gitlab.example.com`.
2. Команда покажет ссылку на страницу создания токена. Создайте Personal Access Token со scope `api` и **обязательно задайте срок действия**.
3. Вставьте токен. Ввод скрыт; в Git Bash (mintty) скрыть его при вводе нельзя, поэтому сразу после ввода строка с токеном стирается с экрана.
4. Токен проверяется запросом к GitLab и сохраняется. Для каждого адреса GitLab хранится свой токен.

Требования к токену (проверяются при `imo login`):

- есть scope `api`; лишние scope допускаются с предупреждением;
- нет scope `sudo` и `admin_mode` — такой токен не сохранится;
- задан срок действия; если он дольше 90 дней, будет предупреждение.

Токен передаётся только по HTTPS: адреса `http://` в `--host` и `GITLAB_URL` отклоняются. Если GitLab использует корпоративный сертификат и появляется ошибка SSL, укажите путь к сертификату в `SSL_CERT_FILE` — не отключайте проверку сертификатов.

```bash
imo logout                                    # удалить токен для текущего GitLab
imo logout --host https://gitlab.example.com
```

`imo logout` удаляет токен только с компьютера. Чтобы он перестал действовать, отзовите его в GitLab (Preferences → Access Tokens). Если ноутбук потерян или украден, отзовите токен в GitLab как можно скорее.

Особенности:

- В Windows токен виден в «Диспетчере учётных данных» → «Учётные данные Windows» под именем `imo`.
- В macOS при первом обращении система может спросить доступ к Keychain — выберите «Всегда разрешать».
- В WSL, по SSH и на серверах Linux без графической среды хранилища обычно нет, и `imo login` / `imo mr` завершатся ошибкой. В этом случае передайте токен через переменные окружения (см. ниже).

#### Токен из переменной окружения

Если системного хранилища нет (WSL, SSH, CI), `imo mr` может взять токен из `GITLAB_TOKEN`. Вместе с ним обязательно задайте `GITLAB_URL` — адрес GitLab, для которого выдан токен: токен из окружения отправляется только туда, а без `GITLAB_URL` команда завершится ошибкой.

```bash
export GITLAB_URL=https://gitlab.example.com
export GITLAB_TOKEN=glpat-...
imo mr
```

`GITLAB_TOKEN` важнее сохранённого через `imo login` токена. Учтите, что переменная окружения видна всем процессам, запущенным из этой оболочки, включая скрипты npm-пакетов; там, где хранилище доступно, используйте `imo login`.

### `imo ci`

Удаляет `.nuxt` и `node_modules`, затем устанавливает зависимости заново.

```bash
imo ci
```

Эквивалент:

```bash
rm -rf .nuxt node_modules/
npm ci
```

Работает на всех платформах: папки удаляются средствами Python, `rm` не нужен.

Если в текущей папке нет `package-lock.json`, команда ничего не удаляет и завершается с ошибкой. Если не найден `npm`, команда тоже завершается с ошибкой, ничего не удаляя. При любой другой ошибке работа останавливается и сообщает о причине.

## Примечание о `--dry-run`

Команды в режиме `-d` выводятся с экранированием в стиле bash/zsh (одинарные кавычки):

```text
git commit -m 'fix(-PROJECT-101): fixed map'
```

В bash, zsh и Git Bash их можно скопировать и выполнить как есть, в PowerShell — тоже, если в сообщении нет апострофов. В cmd.exe одинарные кавычки не работают: замените их на двойные.

## Разработка

Структура проекта:

```text
imo/
  main.py            # разбор аргументов и запуск команды
  utils.py           # общие функции: запуск процессов, работа с веткой, push
  gitlab.py          # GitLab API и хранение токена (keyring)
  __main__.py        # запуск через python -m imo
  commands/
    commit.py        # imo commit
    merge.py         # imo merge
    mr.py            # imo mr
    task.py          # imo task
    auth.py          # imo login / imo logout
    ci.py            # imo ci
```

Запуск из локальной копии без установки (из корня репозитория; для `imo mr`, `imo login` и `imo logout` нужен пакет `keyring`: `pip install keyring`):

```bash
python -m imo --help
```

Чтобы проверить команду в другом проекте, установите локальную копию поверх текущей:

```bash
pipx install --force .
```

### Как добавить команду

1. Создайте файл `imo/commands/<команда>.py` с двумя функциями:
    - обработчик, который принимает `args` и возвращает код выхода (`0` — успех);
    - `register(subparsers)`, которая добавляет подкоманду и её флаги и вызывает `set_defaults(func=<обработчик>)`.
2. Добавьте модуль в список `COMMANDS` в `imo/main.py`.
3. Опишите команду в разделе «Команды» этого README.

В `set_defaults` можно указать:

- `needs_git=True` — перед запуском проверить, что `git` установлен;
- `pass_extra_args=True` — не падать на неизвестных флагах, а передать их обработчику в `args.git_args` (так `imo commit` пробрасывает флаги в `git commit`).

Минимальный пример:

```python
from imo.utils import run


def hello(args):
    return run(["git", "status"])


def register(subparsers):
    parser = subparsers.add_parser("hello", allow_abbrev=False, help="Пример команды")
    parser.set_defaults(func=hello, needs_git=True)
```

После изменений поднимите `version` в `pyproject.toml`, иначе `pipx upgrade imo` не подтянет новую версию.
