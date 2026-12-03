# IdaMacrO - макро-команды для работы с проектами idaproject.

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
