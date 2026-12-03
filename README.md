# IMO - макро-команды для работы с проектами idaproject.

## Установка

Нужен Python 3.8+ и [pipx](https://pipx.pypa.io/):

```bash
python -m pip install --user pipx
python -m pipx ensurepath
```

`ensurepath` добавляет папку `~/.local/bin` в PATH пользователя Windows. Новый PATH видят только **заново запущенные** программы: закройте и откройте терминал, а если работаете во встроенном терминале VS Code — перезапустите VS Code целиком (новой вкладки терминала недостаточно).

Установка `imo` из репозитория:

```bash
pipx install git+https://github.com/shalygin-da/imo
```

Или из локальной папки:

```bash
pipx install .
```

Обновление / удаление:

```bash
pipx upgrade imo
pipx uninstall imo
```

### `imo: command not found` / `pipx: command not found`

1. Перезапустите терминал или VS Code целиком.
2. Если не помогло (например, Git Bash запущен из другого окружения), добавьте папку в PATH вручную:

    ```bash
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    source ~/.bashrc
    ```

3. Если не находится сам `pipx`, вызывайте его через Python: `python -m pipx ...`.

### `imo commit`

Создаёт Git-коммит с автоматически сформированным префиксом на основе текущей ветки.

```bash
imo commit -m "fixed map"
```

Например, для ветки `fix/map-PROJECT-101` сообщение будет:

```text
fix(-PROJECT-101): fixed map
```

Дополнительные флаги:

- `-f "index"` — добавить название файла или компонента в префикс.
- `-p` / `--push` — выполнить `git push` после успешного коммита.
- `-a` / `--all` — добавить в коммит все изменённые отслеживаемые файлы (`git commit -a`), можно писать `-am "сообщение"`.
- `-d` / `--dry-run` — показать команду и сообщение без выполнения.
- `-t "type-name"` — перезаписать тип коммита (напр. feat -> fix).

Любые другие флаги передаются в `git commit` как есть, например:

```bash
imo commit -m "fixed map" --no-verify
imo commit -m "fixed map" --amend
imo commit -m "fixed map" -- src/map.vue
```

Сокращения длинных флагов не поддерживаются: пишите `--all` полностью, а не `--al`.

### `imo merge`

Переключается на целевую ветку, выполняет `git pull` и вливает в неё исходную ветку.

```bash
imo merge -b develop
```

Эквивалент:

```bash
git checkout develop
git pull
git merge fix/map-PROJECT-101
```

Дополнительные флаги:

- `-s` / `--skip-pull` — пропустить `git pull`.
- `-p` / `--push` — выполнить `git push` после успешного слияния.
- `-d` / `--dry-run` — показать последовательность команд без выполнения.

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

Если в текущей папке нет `package-lock.json`, команда ничего не удаляет и завершается с ошибкой. При любой другой ошибке она останавливается и сообщает о её причине.
