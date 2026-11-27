# Этап 4: сверка порядка установки с pip

Сверка выполнена 13.11.2026 для `requests==2.32.3` на Python 3.12, Linux aarch64, с глубиной графа 1. `pip` запускался только в безопасном режиме `--dry-run --ignore-installed --no-cache-dir`; проект ничего не устанавливал.

## Вывод анализатора

```text
requests: charset-normalizer, idna, urllib3, certifi
installation_order=certifi -> charset-normalizer -> idna -> urllib3 -> requests
```

## Вывод pip

Команда:

```sh
python3 -m pip install --dry-run --ignore-installed --no-cache-dir requests==2.32.3
```

pip разрешил прямые зависимости `certifi`, `charset-normalizer`, `idna`, `urllib3` и вывел итог: `Would install certifi-2026.10.23 charset-normalizer-3.5.2 idna-3.20 requests-2.32.3 urllib3-2.8.0`.

## Сопоставление и ограничения

На уровне набора прямых зависимостей обе реализации совпали; анализатор сформировал dependency-first порядок и оставил `requests` последним. Конкретный порядок независимых зависимостей может отличаться: графовый алгоритм использует сортированный DFS, а pip выбирает внутренний порядок разрешения/подготовки установок. В тесте анализатор фиксировал PyPI metadata и глубину 1; pip разрешал версии по текущей платформе и выбранным версиям зависимостей. Не включённые extras исключаются; markers, extras, ограничения версий и окружение платформы не реализованы полностью, поэтому для сложных пакетов возможны расхождения. Это не замена полноценному resolver.
