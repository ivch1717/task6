# Отчёт о статическом анализе

## Black

### До исправлений

Команда `python -m black --check --diff src` нашла семь файлов, требующих форматирования. Для `AccountManager.py` Black выдал ошибку отступа на строке 117. Причина была выше, в объявлении `call_register` на строке 97.

```text
7 files would be reformatted, 4 files would be left unchanged, 1 file would fail to reformat.
```

### Исправления

В `AccountManager.py` у `call_register` отсутствовал отступ, поэтому файл не разбирался Python. Я добавил четыре пробела перед `def`, чтобы метод оказался внутри класса.

После исправления отступа я запустил `python -m black src`, чтобы привести оформление к правилам Black.

| Файлы | Что изменил Black |
| --- | --- |
| `Account.py`, `IAccountDataSource.py`, `IAuthorizationSource.py`, `OperationException.py` | Добавил отсутствующий перевод строки в конце каждого файла. |
| `AccountManager.py` | Разбил длинные вызовы и объявление конструктора на несколько строк. Оформил многострочные ветки `case` в круглых скобках. |
| `Client.py` | Добавил завершающие запятые в многострочные списки кодов ошибок и перевод строки в конце файла. Заменил одинарные кавычки на двойные в `float("nan")`. |
| `ApiClient.py` | Привёл к единому стилю кавычки и пробелы, переоформил словари и вызовы `requests.post`, добавил перевод строки в конце файла. |
| `OperationResponse.py` | Расставил пробелы в срезах, добавил запятую в словарь сообщений, переоформил длинные вызовы `OperationResponse(...)` и добавил перевод строки в конце файла. |

### После исправлений

Повторная проверка Black с флагами `--check --diff` прошла для всех 12 Python-файлов в `src`. Проверки запускались по одному файлу и завершились с кодом 0.

```text
Black --check --diff passed for 12/12 files in src. Each check exited with code 0.
```

## Flake8

### До исправлений

Команда `python -m flake8 src --extend-ignore=CCR001 --statistics --count` нашла 53 замечания. В том числе Flake8 указал на обращения к неопределённым именам `random` в `Account.py` и `timeout` в `ApiClient.py`.

```text
4     E203 whitespace before ':'
35    E501 line too long (81 > 79 characters)
11    F401 'string' imported but unused
1     F811 redefinition of unused 'Lock' from line 3
2     F821 undefined name 'random'
53
```

### Исправления

| Файл | Ошибка и правка |
| --- | --- |
| `Account.py` | Удалил неиспользуемый импорт `string` (`F401`). Удалил поле `_private_key` и его инициализацию (`F821`). Ключ нигде не читался, а вызов неопределённого `random` прерывал создание аккаунта. |
| `ApiClient.py` | Удалил неиспользуемые импорты `closing` и `urlencode` (`F401`). Из `withdraw` убрал отладочную задержку с неопределённым `timeout` (`F821`). Теперь после успешного HTTP-запроса метод разбирает ответ сервера. |
| `AccountManager.py` | Удалил неиспользуемые импорты `atexit`, `threading`, `collections` и `Dict` (`F401`). Оставил один импорт `Lock` (`F811`). |
| `OperationResponse.py` | Удалил неиспользуемые импорты `Optional`, `Union`, `javaobj` и `JavaInt` (`F401`). Для десериализации используется `load` из `javaobj`. |
| `.flake8` | Установил предел в 88 символов для `E501`, чтобы он совпадал с пределом Black. Для `src/ru/hse/OperationResponse.py` добавил исключение `E203` из-за пробелов в срезах, которые расставляет Black, например `string[ind + 1 :]`. |

### Ошибки, найденные при запуске тестов

- Из начала `TestServerlessAccountManagerAuth.py` удалил семь строк PowerShell, которые вызывали `SyntaxError` при сборе тестов.
- В `OperationResponse.__str__` заменил вызов строки `sb()` на возврат `sb`. Вложенный ответ теперь можно вывести, не получив `TypeError`.
- Java-сервер может выдать идентификатор первой сессии `0`. В `AccountManager.call_register` проверяю целочисленный тип идентификатора. В `call_logout` и системных тестах проверяю наличие идентификатора через `None`, чтобы `0` считался действительным.

### После исправлений

Команда `python -m flake8 src --extend-ignore=CCR001 --count` завершилась с кодом 0.

```text
0
```

Black прошёл для всех 12 Python-файлов в `src`. Полный прогон pytest с Java 21 в отдельной временной копии проекта дал такой результат.

```text
71 passed in 10.86s
```

## Когнитивная сложность

### До исправлений

Команда `python -m flake8 src --select=CCR001 --max-cognitive-complexity=7 --count` нашла четыре метода со сложностью выше 7.

```text
src\ru\hse\Account.py:19:5: CCR001 Cognitive complexity is too high (11 > 7)
src\ru\hse\Account.py:43:5: CCR001 Cognitive complexity is too high (8 > 7)
src\ru\hse\Account.py:63:5: CCR001 Cognitive complexity is too high (9 > 7)
src\ru\hse\OperationResponse.py:53:5: CCR001 Cognitive complexity is too high (8 > 7)
4
```

### Исправления

В `Account` вынес повторяющуюся обработку ответов в `_normalize_balance_response`. Метод обрабатывает общие ошибки, проверяет тип суммы и возвращает `INCORRECT_RESPONSE` для неподходящего ответа. Его когнитивная сложность равна 5.

| Метод | До | После | Что изменил |
| --- | ---: | ---: | --- |
| `Account.withdraw` | 11 | 3 | Передал общую обработку ответа в `_normalize_balance_response`. Для снятия денег проверка суммы типа `float` применяется к кодам `SUCCEED` и `NO_MONEY`. Ответ `INCORRECT_SESSION` обрабатывается в самом методе. |
| `Account.deposit` | 8 | 2 | Заменил повторяющиеся условия вызовом общего метода и удалил недостижимый `return 42` после возврата `NOT_LOGGED_RESPONSE`. |
| `Account.get_balance` | 9 | 3 | Передал общую обработку ответа в `_normalize_balance_response`. При `INCORRECT_SESSION` метод создаёт отдельный ответ с этим кодом. |
| `OperationResponse.from_string` | 8 | 7 | Удалил недостижимую ветку `elif False` с `return 42`. |

### После исправлений

Повторная команда с порогом 7 завершилась с кодом 0.

```text
0
```

Black прошёл для всех 12 Python-файлов в `src`. Обычная проверка Flake8 выдала 0 замечаний. Полный прогон pytest с Java 21 завершился успешно.

```text
71 passed in 10.42s
```

## Pyrefly

### До исправлений

Запустил `pyrefly check --summarize-errors` с файлом `pyrefly.toml` из архива задания. Анализатор нашёл 14 ошибок и 2 предупреждения.

```text
bad-index: 3 instances
bad-argument-count: 2 instances
bad-argument-type: 2 instances
bad-return: 2 instances
unexpected-keyword: 2 instances
bad-function-definition: 1 instance
bad-override-param-name: 1 instance
missing-argument: 1 instance
unnecessary-type-conversion: 1 instance
untyped-import: 1 instance
INFO 14 errors (2 warnings)
```

### Исправления

| Диагностика | Причина и правка |
| --- | --- |
| `bad-return` в `Account.py` | Из-за присваиваний `None` в теле `OperationResponse` анализатор допускал возврат `None` для готовых ответов. Объявил эти атрибуты как `ClassVar["OperationResponse"]`. Экземпляры присваиваются после объявления класса. |
| `bad-function-definition` в `OperationResponse.py` | Удалил неиспользуемый метод `helper_function`, объявленный без параметра экземпляра. |
| `bad-argument-type` в `AccountManager.py` | `get_encoded_password` возвращает `str \| None`, а `call_register` и `call_login` принимают `str`. Добавил обработку `None` с кодом `NULL_ARGUMENT` перед вызовами. |
| `bad-argument-count`, `missing-argument`, `unexpected-keyword` в `AccountManager.py` | Конструктор `OperationException` принимает один объект ответа. В трёх ветках обработки неожиданного ответа создал `OperationResponse` с кодом `INCORRECT_RESPONSE` и исходным ответом в теле, затем передал его в исключение. |
| `bad-index` в `Client.py` | `get_exceptions` возвращает копию списка, но был объявлен как `Collection`, для которой срезы не предусмотрены. Указал фактический тип `list[OperationException]` в `AccountManager.py`. |
| `bad-override-param-name` в `ApiClient.py` | Привёл сигнатуру `deposit` к `IAccountDataSource`, включая имя параметра `balance`. В HTTP-запросе сумма передаётся в поле `"amount"` по формату сервера. |
| `unnecessary-type-conversion` в `Account.py` | Убрал вызов `int()`, так как у `response.code` уже тип `int`. |
| `untyped-import` в `ApiClient.py` | Установил `types-requests==2.32.4.20260324` и указал версию в `requirements.txt`, чтобы проверка типов `requests` воспроизводилась при установке зависимостей. |

### После исправлений

Повторная проверка Pyrefly с конфигурацией из архива завершилась с кодом 0.

```text
=== Error Summary ===
No errors found!
INFO 0 errors
```

Black прошёл для всех 12 Python-файлов в `src`. Обычная проверка Flake8 и проверка когнитивной сложности выдали по 0 замечаний. Дополнительно проверил ветки обработки отсутствующего пароля и неожиданного ответа. Полный прогон pytest с Java 21 завершился успешно.

```text
71 passed in 11.10s
```

## Vulture

### До исправлений

Команда `python -m vulture src` выдала 21 замечание, а `python -m vulture src tests` — 137. Часть замечаний относилась к реально используемому коду.

```text
src\ru\hse\client\ApiClient.py:78: unused method 'ping_server' (60% confidence)
src\ru\hse\client\Client.py:7: unused class 'Client' (60% confidence)
src\ru\hse\OperationResponse.py:25: unused variable 'ACCOUNT_MANAGER_RESPONSE' (60% confidence)
tests\ru\hse\client\TestServerClientSystem.py:24: unused method 'server_for_tests' (60% confidence)
tests\ru\hse\client\TestServerlessAccountManagerAuth.py:21: unused variable 'encoded_password' (60% confidence)
tests\ru\hse\client\TestServerlessAccountManagerAuth.py:26: unused attribute 'return_value' (60% confidence)
```

### Исправления

| Где | Что изменил и почему |
| --- | --- |
| `ApiClient.py`, `IAuthorizationSource.py` | Удалил `ping_server` и `ping`, включая декларацию `ping` в интерфейсе. В исходниках и тестах нет вызывающего кода. Вместе с методами ушли неиспользуемый параметр `retry_count` и импорт `subprocess`. |
| `Client.py` | Удалил тестовый метод `get_account_manager`. Тесты обращаются к клиенту через его рабочие методы. |
| `OperationResponse.py` | Удалил объявления и инициализацию семи экземпляров, на которые не было ссылок в проекте. Это `ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE` и `ALREADY_INITIATED_RESPONSE`. |
| Тесты авторизации и операций с балансом | Удалил неиспользуемые переменные `encoded_password`, `encodedIncorrect` и лишнюю подготовку в тесте создания менеджера с пустым аргументом. В тесте выхода исправил `activeSession` на реальное имя поля `active_session`. |

### Ложные срабатывания

В `vulture_whitelist.py` добавлены четыре ссылки. Vulture учитывает их при анализе переданных файлов.

- `Client` используется тестами и служит входной точкой клиента. При анализе только `src` вызовы класса находятся вне проверяемых файлов.
- `TestServerClientSystem.server_for_tests` вызывается pytest автоматически как фикстура с `autouse=True`.
- `Mock.return_value` используется при вызове мока, чтобы вернуть заданный в тесте ответ. На эти настройки пришлось 78 замечаний.
- `Mock.side_effect` используется при вызове мока, чтобы выбросить ошибку или последовательно вернуть значения. На эти настройки пришлось 5 замечаний.

### После исправлений

Обе команды завершились с кодом 0.

```powershell
python -m vulture src vulture_whitelist.py
python -m vulture src tests vulture_whitelist.py
```

```text
src with whitelist: 0 findings
src and tests with whitelist: 0 findings
```

Black, Flake8, проверка когнитивной сложности и Pyrefly прошли. Полный прогон pytest с Java 21 завершился успешно.

```text
71 passed in 10.59s
```

## Bandit

### До исправлений

Запустил Bandit 1.9.4 для `src` и `tests` без фильтра по уровню. Сводка по кодам из JSON-вывода приведена ниже.

```text
src   exit 1   12 findings   B101=3 B107=1 B113=6 B403=1 B501=1
tests exit 1  181 findings   B101=142 B105=32 B110=2 B311=2 B404=1 B603=1 B607=1
```

### Исправления в исходниках

| Код | Что изменил и почему |
| --- | --- |
| `B113` | Все шесть методов `ApiClient` используют общий метод `_post` с `timeout=10`. Это задаёт таймауты подключения и чтения. При таймауте клиент возвращает `CONNECTION_ERROR`. |
| `B501` | Убрал `verify=False` из запроса пополнения счёта. Проверку сертификата HTTPS выполняет `requests` со штатными настройками. |
| `B101` | Заменил три `assert` в `AccountManager` на явные проверки источника авторизации. При отсутствии источника методы возвращают `CONNECTION_ERROR`, в том числе при запуске Python с оптимизациями. |
| `B107` | Указал `None` как значение по умолчанию для отсутствующего пароля в `get_encoded_password`. |
| `B403` | Для импорта `pickle` указал точечное исключение `# nosec B403`. Единственное применение модуля — `pickle.dumps` для записи результата в существующем формате. Ответы Java-сервера разбираются через `javaobj`. Проверка с `--ignore-nosec` показывает ровно это замечание. |

### Анализ тестов

- `B607`. Фикстура запускает Java по абсолютному пути, найденному в окружении, и передаёт абсолютный путь к комплектному JAR.
- `B110`. Фикстура останавливает свой процесс в `finally`, в том числе при ошибке запуска. При превышении заданного времени ожидания завершает процесс принудительно.
- `B311`. Для уникальных имён тестовых аккаунтов использовал `secrets.token_hex`. Эти имена нужны для уменьшения коллизий в системных тестах.
- `B101` и `B105`. 142 проверки `assert` проверяют результаты тестов в pytest. 32 строковых пароля задают искусственные входные данные в тестах с моками.
- `B404` и `B603`. Использование `subprocess` проверено в фикстуре. Фикстура передаёт список аргументов с фиксированным комплектным JAR и запускает Java без оболочки.

### После исправлений

`bandit -r src` завершился с кодом 0. Bandit указал одно точечное исключение `B403`.

```text
Test results:
    No issues identified.
```

В дополнительном анализе `tests` осталось 176 диагностик, разобранных выше.

```text
tests exit 1  176 findings   B101=142 B105=32 B404=1 B603=1
```

На моках проверил адрес, тело запроса, таймаут и проверку сертификатов для всех шести методов клиента. Black, Flake8, проверка когнитивной сложности, Pyrefly и Vulture прошли. Полный прогон pytest с Java 21 завершился успешно.

```text
71 passed in 11.02s
```
