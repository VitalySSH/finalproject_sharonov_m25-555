# ValutaTrade Hub

Платформа для отслеживания и торговли валютами -
комплексное консольное приложение для управления виртуальным портфелем фиатных и криптовалют.

## Описание

ValutaTrade Hub состоит из двух основных сервисов:

- **Core Service**: Главное приложение с CLI интерфейсом для управления пользователями, портфелями и торговыми операциями
- **Parser Service**: Сервис для получения актуальных курсов валют из внешних API (CoinGecko и ExchangeRate-API)

## Возможности

- Регистрация и аутентификация пользователей
- Управление портфелем валют (фиатных и криптовалют)
- Покупка и продажа валют с автоматическим расчётом стоимости
- Получение актуальных курсов валют в реальном времени
- История всех транзакций
- Логирование всех операций
- Автоматическое обновление курсов по расписанию

## Установка

### Требования

- Python 3.10+
- Poetry

### Шаги установки

1. Клонировать репозиторий:
```bash
git clone <repository-url>
cd finalproject_sharonov_m25-555
```

2. Установить зависимости:
```bash
make install
```

3. Настроить API ключ для ExchangeRate-API:

Создайте файл `.env` в корне проекта:
```bash
echo "EXCHANGERATE_API_KEY=your_api_key_here" > .env
```

Получить бесплатный ключ можно на https://www.exchangerate-api.com/

## Запуск

### Через Makefile:
```bash
make project
```

### Через Poetry:
```bash
poetry run project
```

### Напрямую:
```bash
python3 main.py
```

## Использование

### Основные команды

#### Регистрация и вход
```bash
> register --username user --password 1234
> login --username alice --password 1234
```

#### Просмотр портфеля
```bash
> show-portfolio
> show-portfolio --base EUR
```

#### Покупка и продажа валют
```bash
> buy --currency BTC --amount 0.05
> sell --currency BTC --amount 0.01
```

#### Получение курса
```bash
> get-rate --from USD --to BTC
> get-rate --from EUR --to USD
```

#### Обновление курсов
```bash
> update-rates
> update-rates --source coingecko
> update-rates --source exchangerate
```

#### Просмотр курсов
```bash
> show-rates
> show-rates --currency BTC
> show-rates --top 3
```

### Поддерживаемые валюты

**Фиатные:**
- USD - US Dollar
- EUR - Euro
- GBP - British Pound
- RUB - Russian Ruble

**Криптовалюты:**
- BTC - Bitcoin
- ETH - Ethereum
- SOL - Solana

## Кэш и TTL

Курсы валют кэшируются в `data/rates.json` с TTL (Time To Live) = 300 секунд (5 минут).

При запросе курса через `get-rate`:
- Если курс свежий (моложе 5 минут) - возвращается из кэша
- Если курс устарел - выводится сообщение о необходимости обновления через `update-rates`

История всех курсов сохраняется в `data/exchange_rates.json` для аналитики.

## Логирование

Все операции логируются в `logs/actions.log`:

- Регистрация и вход пользователей
- Покупка и продажа валют
- Обновление курсов
- Ошибки и исключения

## Сборка пакета

```bash
make build
make publish
make package-install
```

## Проверка качества кода

```bash
make lint
```

## Безопасность

- Пароли хранятся в виде SHA-256 хеша с уникальной солью
- API ключи загружаются из переменных окружения
- Атомарная запись в JSON файлы (tmp → rename)

## Демонстрация

### Запись GIF

1. Выполните команды из файла `QUICK_DEMO.txt` или следуйте подробному сценарию в `DEMO_SCENARIO.md`

2. Сгенерируйте GIF:
```bash
terminalizer render demo
```

Результат: файл `demo.gif` с демонстрацией работы приложения.

Подробная инструкция: см. `DEMO_SCENARIO.md`

## Разработка

### Стиль кода

Проект следует PEP8 с проверкой через Ruff:
```bash
poetry run ruff check .
```

## Лицензия

Учебный проект

## Демонстрация работы

Для просмотра демонстрации работы приложения см. файл `demo.gif`.

## Автор

Vitaly Sharonov - Developer
