# IMO — Кастомные git-команды для работы с проектами idaproject.

## Установка

Нужен Python 3.8+ и [pipx](https://pipx.pypa.io/):

```bash
python -m pip install --user pipx
python -m pipx ensurepath   # затем перезапустите терминал
```

Установка `imo` из репозитория:

```bash
pipx install git+https://<git-host>/<group>/imo.git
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
- `--dry-run` — показать команду и сообщение без выполнения.
- `-t "type-name"` — Перезаписать тип коммита (напр. feat -> fix).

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
- `-sp` / `--skip-pull` — пропустить `git pull`.
- `-p` / `--push` — выполнить `git push` после успешного слияния.
- `--dry-run` — показать последовательность команд без выполнения.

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

Команда останавливается при ошибке и сообщает о её причине.