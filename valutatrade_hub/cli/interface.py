import shlex
from datetime import datetime
from typing import Dict, List, Optional, Any
from valutatrade_hub.core.usecases import (
    UserService,
    PortfolioService,
    TradingService,
    RatesService
)
from valutatrade_hub.core.exceptions import (
    InsufficientFundsError,
    CurrencyNotFoundError,
    ApiRequestError,
)
from valutatrade_hub.parser_service.config import ParserConfig
from valutatrade_hub.parser_service.api_clients import (
    CoinGeckoClient,
    ExchangeRateApiClient
)
from valutatrade_hub.parser_service.storage import RatesStorage
from valutatrade_hub.parser_service.updater import RatesUpdater
from valutatrade_hub.infra.database import DatabaseManager


class CLI:
    """Командный интерфейс приложения."""
    
    def __init__(self) -> None:
        self.user_service = UserService()
        self.portfolio_service = PortfolioService()
        self.trading_service = TradingService()
        self.rates_service = RatesService()
        self.current_user_id: Optional[int] = None
        self.current_username: Optional[str] = None
    
    def run(self) -> None:
        """Запускает главный цикл обработки команд."""
        print("ValutaTrade Hub - Платформа для торговли валютами")
        print("Введите 'help' для списка команд или 'exit' для выхода\n")
        
        while True:
            try:
                line = input("> ").strip()
                if not line:
                    continue
                
                parts = shlex.split(line)
                command = parts[0].lower()
                args = parts[1:]
                
                if command == "exit":
                    print("До свидания!")
                    break
                elif command == "help":
                    self.show_help()
                elif command == "register":
                    self.cmd_register(args)
                elif command == "login":
                    self.cmd_login(args)
                elif command == "show-portfolio":
                    self.cmd_show_portfolio(args)
                elif command == "buy":
                    self.cmd_buy(args)
                elif command == "sell":
                    self.cmd_sell(args)
                elif command == "get-rate":
                    self.cmd_get_rate(args)
                elif command == "update-rates":
                    self.cmd_update_rates(args)
                elif command == "show-rates":
                    self.cmd_show_rates(args)
                else:
                    print(f"Неизвестная команда: {command}")
                    print("Введите 'help' для списка команд")
            
            except KeyboardInterrupt:
                print("\nДо свидания!")
                break
            except Exception as e:
                print(f"Ошибка: {e}")

    @staticmethod
    def show_help() -> None:
        """Показывает справку по командам."""
        print("\nДоступные команды:")
        print(
            "  register --username <имя> --password <пароль>  "
            "- Регистрация"
        )
        print(
            "  login --username <имя> --password <пароль>     "
            "- Вход"
        )
        print(
            "  show-portfolio [--base <валюта>]               "
            "- Показать портфель"
        )
        print(
            "  buy --currency <код> --amount <сумма>          "
            "- Купить валюту"
        )
        print(
            "  sell --currency <код> --amount <сумма>         "
            "- Продать валюту"
        )
        print(
            "  get-rate --from <код> --to <код>               "
            "- Получить курс"
        )
        print(
            "  update-rates [--source <источник>]             "
            "- Обновить курсы"
        )
        print(
            "  show-rates [--currency <код>] [--top <N>]      "
            "- Показать курсы"
        )
        print(
            "  help                                            "
            "- Показать помощь"
        )
        print(
            "  exit                                            "
            "- Выход\n"
        )

    @staticmethod
    def parse_args(args: List[str]) -> Dict[str, Any]:
        """Парсит аргументы команды."""
        result: Dict[str, Any] = {}
        i = 0
        while i < len(args):
            if args[i].startswith("--"):
                key = args[i][2:]
                if (
                    i + 1 < len(args)
                    and not args[i + 1].startswith("--")
                ):
                    result[key] = args[i + 1]
                    i += 2
                else:
                    result[key] = True
                    i += 1
            else:
                i += 1
        return result
    
    def cmd_register(self, args: List[str]) -> None:
        """Обрабатывает команду регистрации."""
        parsed = self.parse_args(args)
        username = parsed.get("username")
        password = parsed.get("password")
        
        if not username or not password:
            print(
                "Использование: register --username <имя> "
                "--password <пароль>"
            )
            return
        
        try:
            user_id = self.user_service.register(username, password)
            print(
                f"Пользователь '{username}' зарегистрирован "
                f"(id={user_id}). Войдите: login --username "
                f"{username} --password ****"
            )
        except ValueError as e:
            print(str(e))
    
    def cmd_login(self, args: List[str]) -> None:
        """Обрабатывает команду авторизации."""
        parsed = self.parse_args(args)
        username = parsed.get("username")
        password = parsed.get("password")
        
        if not username or not password:
            print(
                "Использование: login --username <имя> "
                "--password <пароль>"
            )
            return
        
        try:
            user_id = self.user_service.login(username, password)
            self.current_user_id = user_id
            self.current_username = username
            print(f"Вы вошли как '{username}'")
        except ValueError as e:
            print(str(e))
    
    def cmd_show_portfolio(self, args: List[str]) -> None:
        """Обрабатывает команду просмотра портфеля."""
        if not self.current_user_id:
            print("Сначала выполните команду login")
            return
        
        parsed = self.parse_args(args)
        base = parsed.get("base", "USD")
        
        try:
            result = self.portfolio_service.show_portfolio(
                self.current_user_id,
                base
            )
            
            if not result:
                print("Портфель не найден")
                return
            
            wallets = result["wallets"]
            total_value = result["total_value"]
            base_currency = result["base_currency"]
            
            if not wallets:
                print(
                    f"Портфель пользователя "
                    f"'{self.current_username}' пуст"
                )
                return
            
            print(
                f"Портфель пользователя '{self.current_username}' "
                f"(база: {base_currency}):"
            )
            for w in wallets:
                print(
                    f"- {w['currency_code']}: {w['balance']:.4f}  → "
                    f"{w['value_in_base']:.2f} {base_currency}"
                )
            print("-" * 50)
            print(f"ИТОГО: {total_value:,.2f} {base_currency}")
        
        except CurrencyNotFoundError as e:
            print(str(e))
    
    def cmd_buy(self, args: List[str]) -> None:
        """Обрабатывает команду покупки."""
        if not self.current_user_id:
            print("Сначала выполните команду login")
            return
        
        parsed = self.parse_args(args)
        currency = parsed.get("currency")
        amount = parsed.get("amount")
        
        if not currency or not amount:
            print(
                "Использование: buy --currency <код> "
                "--amount <сумма>"
            )
            return
        
        try:
            amount_float = float(amount)
            result = self.trading_service.buy(
                self.current_user_id,
                currency,
                amount_float
            )
            
            print(
                f"Покупка выполнена: {result['amount']:.4f} "
                f"{result['currency_code']}",
                end=""
            )
            if result['rate']:
                print(
                    f" по курсу {result['rate']:.4f} "
                    f"USD/{result['currency_code']}"
                )
            else:
                print()
            
            print("Изменения в портфеле:")
            old_balance = result['new_balance'] - result['amount']
            print(
                f"- {result['currency_code']}: было "
                f"{old_balance:.4f} → стало "
                f"{result['new_balance']:.4f}"
            )
            
            if result['estimated_cost'] > 0:
                print(
                    f"Оценочная стоимость покупки: "
                    f"{result['estimated_cost']:,.2f} USD"
                )
        
        except (ValueError, CurrencyNotFoundError) as e:
            print(str(e))
    
    def cmd_sell(self, args: List[str]) -> None:
        """Обрабатывает команду покупки."""
        if not self.current_user_id:
            print("Сначала выполните команду login")
            return
        
        parsed = self.parse_args(args)
        currency = parsed.get("currency")
        amount = parsed.get("amount")
        
        if not currency or not amount:
            print(
                "Использование: sell --currency <код> "
                "--amount <сумма>"
            )
            return
        
        try:
            amount_float = float(amount)
            result = self.trading_service.sell(
                self.current_user_id,
                currency,
                amount_float
            )
            
            print(
                f"Продажа выполнена: {result['amount']:.4f} "
                f"{result['currency_code']}",
                end=""
            )
            if result['rate']:
                print(
                    f" по курсу {result['rate']:.2f} "
                    f"USD/{result['currency_code']}"
                )
            else:
                print()
            
            print("Изменения в портфеле:")
            old_balance = result['new_balance'] + result['amount']
            print(
                f"- {result['currency_code']}: было "
                f"{old_balance:.4f} → стало "
                f"{result['new_balance']:.4f}"
            )
            
            if result['estimated_revenue'] > 0:
                print(
                    f"Оценочная выручка: "
                    f"{result['estimated_revenue']:,.2f} USD"
                )
        
        except (
            ValueError,
            InsufficientFundsError,
            CurrencyNotFoundError
        ) as e:
            print(str(e))
    
    def cmd_get_rate(self, args: List[str]) -> None:
        """Обрабатывает команду получения курса валют."""
        parsed = self.parse_args(args)
        from_code = parsed.get("from")
        to_code = parsed.get("to")
        
        if not from_code or not to_code:
            print(
                "Использование: get-rate --from <код> --to <код>"
            )
            return
        
        try:
            result = self.rates_service.get_rate(from_code, to_code)
            updated_at = datetime.fromisoformat(result['updated_at'])
            print(
                f"Курс {from_code.upper()} → {to_code.upper()}: "
                f"{result['rate']:.2f} (обновлено: "
                f"{updated_at.strftime('%d.%m.%Y %H:%M')})"
            )
            print(
                f"Обратный курс {to_code.upper()}→"
                f"{from_code.upper()}: {result['reverse_rate']:.2f}"
            )
        
        except (CurrencyNotFoundError, ApiRequestError) as e:
            print(str(e))
    
    def cmd_update_rates(self, args: List[str]) -> None:
        """Обрабатывает команду обновления валют."""
        parsed = self.parse_args(args)
        source = parsed.get("source")
        
        config = ParserConfig()
        clients = {
            "CoinGecko": CoinGeckoClient(config),
            "ExchangeRate-API": ExchangeRateApiClient(config),
        }
        
        source_filter: Optional[str] = None
        if source:
            if source.lower() == "coingecko":
                source_filter = "CoinGecko"
            elif source.lower() == "exchangerate":
                source_filter = "ExchangeRate-API"
        
        storage = RatesStorage()
        updater = RatesUpdater(clients, storage)

        print("Запуск обновления курсов...")

        try:
            result = updater.run_update(source_filter)

            for src in result["successful_sources"]:
                print(f"Получение данных из {src}... OK")

            for src, error in result["failed_sources"]:
                print(f"ОШИБКА: Не удалось получить данные из {src}: {error}")

            if result["total_rates"] > 0:
                print(
                    f"Запись {result['total_rates']} курсов "
                    f"в data/rates.json..."
                )
                print(
                    f"Обновление успешно. Всего обновлено курсов: "
                    f"{result['total_rates']}."
                )
            else:
                print(
                    "Обновление завершено с ошибками. Проверьте "
                    "logs/actions.log для подробностей."
                )

        except Exception as e:
            print(f"ОШИБКА: Обновление не выполнено: {e}")
    
    def cmd_show_rates(self, args: List[str]) -> None:
        """Обрабатывает команду просмотра валют."""
        parsed = self.parse_args(args)
        currency = parsed.get("currency")
        top = parsed.get("top")
        
        db = DatabaseManager()
        rates_data = db.get_rates()
        
        if not rates_data or not rates_data.get("pairs"):
            print(
                "Локальный кеш курсов пуст. Выполните "
                "'update-rates', чтобы загрузить данные."
            )
            return
        
        pairs = rates_data.get("pairs", {})
        last_refresh = (
            datetime.fromisoformat(rates_data.get("last_refresh"))
            .strftime("%d.%m.%Y %H:%M")
            if rates_data.get("last_refresh") else "неизвестно"
        )

        if currency:
            currency = currency.upper()
            found = False
            print(f"Курсы из кеша (обновлено: {last_refresh}):")
            for pair_key, pair_data in pairs.items():
                if currency in pair_key:
                    print(f"- {pair_key}: {pair_data['rate']}")
                    found = True
            if not found:
                print(f"Курс для '{currency}' не найден в кеше.")
            return

        if top:
            try:
                top_n = int(top)
                sorted_pairs = sorted(
                    pairs.items(),
                    key=lambda x: x[1]["rate"],
                    reverse=True
                )[:top_n]
                print(
                    f"Курсы из кеша (обновлено: {last_refresh}):"
                )
                for pair_key, pair_data in sorted_pairs:
                    print(f"- {pair_key}: {pair_data['rate']}")
            except ValueError:
                print("Параметр --top должен быть числом")
            return

        print(f"Курсы из кеша (обновлено: {last_refresh}):")
        for pair_key, pair_data in pairs.items():
            print(f"- {pair_key}: {pair_data['rate']}")


def main() -> None:
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
