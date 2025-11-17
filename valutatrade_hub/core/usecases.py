from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from valutatrade_hub.core.models import User, Portfolio, Wallet
from valutatrade_hub.core.currencies import get_currency
from valutatrade_hub.core.utils import (
    validate_amount,
    get_current_timestamp
)
from valutatrade_hub.infra.database import DatabaseManager
from valutatrade_hub.infra.settings import SettingsLoader
from valutatrade_hub.decorators import log_action


class UserService:
    """Сервис для работы с пользователями."""
    
    def __init__(self) -> None:
        self.db = DatabaseManager()
    
    @log_action("REGISTER")
    def register(self, username: str, password: str) -> int:
        """Регистрирует нового пользователя."""
        users = self.db.get_users()
        
        if any(u["username"] == username for u in users):
            raise ValueError(
                f"Имя пользователя '{username}' уже занято"
            )
        
        user_id = max([u["user_id"] for u in users], default=0) + 1
        user = User.create_new(user_id, username, password)
        
        users.append({
            "user_id": user.user_id,
            "username": user.username,
            "hashed_password": user.hashed_password,
            "salt": user.salt,
            "registration_date": user.registration_date,
        })
        self.db.save_users(users)
        
        portfolios = self.db.get_portfolios()
        portfolios.append({"user_id": user_id, "wallets": {}})
        self.db.save_portfolios(portfolios)
        
        return user_id
    
    @log_action("LOGIN")
    def login(self, username: str, password: str) -> int:
        """Выполняет вход пользователя."""
        users = self.db.get_users()
        user_data = next(
            (u for u in users if u["username"] == username),
            None
        )
        
        if not user_data:
            raise ValueError(f"Пользователь '{username}' не найден")
        
        user = User(
            user_data["user_id"],
            user_data["username"],
            user_data["hashed_password"],
            user_data["salt"],
            user_data["registration_date"],
        )
        
        if not user.verify_password(password):
            raise ValueError("Неверный пароль")
        
        return user.user_id


class PortfolioService:
    """Сервис для работы с портфелями."""
    
    def __init__(self) -> None:
        self.db = DatabaseManager()
        self.settings = SettingsLoader()
    
    def get_portfolio(self, user_id: int) -> Optional[Portfolio]:
        """Возвращает портфель пользователя."""
        portfolios = self.db.get_portfolios()
        portfolio_data = next(
            (p for p in portfolios if p["user_id"] == user_id),
            None
        )
        
        if not portfolio_data:
            return None
        
        wallets = {}
        for currency_code, wallet_data in portfolio_data[
            "wallets"
        ].items():
            wallets[currency_code] = Wallet(
                wallet_data.get("currency_code", currency_code),
                wallet_data.get("balance", 0.0),
            )
        
        return Portfolio(user_id, wallets)
    
    def save_portfolio(self, portfolio: Portfolio) -> None:
        """Сохраняет портфель в базу данных."""
        portfolios = self.db.get_portfolios()
        
        portfolio_data = {
            "user_id": portfolio.user_id,
            "wallets": {
                code: {
                    "currency_code": code,
                    "balance": wallet.balance
                }
                for code, wallet in portfolio.wallets.items()
            },
        }
        
        found = False
        for i, p in enumerate(portfolios):
            if p["user_id"] == portfolio.user_id:
                portfolios[i] = portfolio_data
                found = True
                break
        
        if not found:
            portfolios.append(portfolio_data)
        
        self.db.save_portfolios(portfolios)
    
    def show_portfolio(
        self,
        user_id: int,
        base_currency: str = "USD"
    ) -> Optional[Dict[str, Any]]:
        """Возвращает информацию о портфеле с курсами."""
        portfolio = self.get_portfolio(user_id)
        if not portfolio:
            return None
        
        rates_data = self.db.get_rates()
        exchange_rates = {}
        
        for pair_key, pair_data in rates_data.get("pairs", {}).items():
            exchange_rates[pair_key] = pair_data["rate"]
        
        wallets_info = []
        for currency_code, wallet in portfolio.wallets.items():
            value_in_base = wallet.balance
            
            if currency_code != base_currency:
                rate_key = f"{currency_code}_{base_currency}"
                if rate_key in exchange_rates:
                    value_in_base = (
                        wallet.balance * exchange_rates[rate_key]
                    )
                else:
                    value_in_base = 0.0
            
            wallets_info.append({
                "currency_code": currency_code,
                "balance": wallet.balance,
                "value_in_base": value_in_base,
            })
        
        total_value = sum(w["value_in_base"] for w in wallets_info)
        
        return {
            "wallets": wallets_info,
            "total_value": total_value,
            "base_currency": base_currency
        }


class TradingService:
    """Сервис для торговых операций."""
    
    def __init__(self) -> None:
        self.db = DatabaseManager()
        self.portfolio_service = PortfolioService()
    
    @log_action("BUY")
    def buy(
        self,
        user_id: int,
        currency_code: str,
        amount: float
    ) -> Dict[str, Any]:
        """Покупает валюту."""
        if not validate_amount(amount):
            raise ValueError(
                "'amount' должен быть положительным числом"
            )
        
        currency_code = currency_code.upper()
        get_currency(currency_code)
        
        portfolio = self.portfolio_service.get_portfolio(user_id)
        if not portfolio:
            raise ValueError("Портфель не найден")
        
        wallet = portfolio.get_wallet(currency_code)
        if wallet is None:
            portfolio.add_currency(currency_code)
            wallet = portfolio.get_wallet(currency_code)
        
        wallet.deposit(amount)
        self.portfolio_service.save_portfolio(portfolio)
        
        rate = self._get_rate_to_usd(currency_code)
        estimated_cost = amount * rate if rate else 0.0
        
        self._record_transaction(
            user_id,
            "BUY",
            currency_code,
            amount,
            rate,
            estimated_cost
        )
        
        return {
            "currency_code": currency_code,
            "amount": amount,
            "rate": rate,
            "estimated_cost": estimated_cost,
            "new_balance": wallet.balance,
        }
    
    @log_action("SELL")
    def sell(
        self,
        user_id: int,
        currency_code: str,
        amount: float
    ) -> Dict[str, Any]:
        """Продает валюту."""
        if not validate_amount(amount):
            raise ValueError(
                "'amount' должен быть положительным числом"
            )
        
        currency_code = currency_code.upper()
        get_currency(currency_code)
        
        portfolio = self.portfolio_service.get_portfolio(user_id)
        if not portfolio:
            raise ValueError("Портфель не найден")
        
        wallet = portfolio.get_wallet(currency_code)
        if wallet is None:
            raise ValueError(
                f"У вас нет кошелька '{currency_code}'. "
                f"Добавьте валюту: она создаётся автоматически "
                f"при первой покупке."
            )
        
        wallet.withdraw(amount)
        self.portfolio_service.save_portfolio(portfolio)
        
        rate = self._get_rate_to_usd(currency_code)
        estimated_revenue = amount * rate if rate else 0.0
        
        self._record_transaction(
            user_id,
            "SELL",
            currency_code,
            amount,
            rate,
            estimated_revenue
        )
        
        return {
            "currency_code": currency_code,
            "amount": amount,
            "rate": rate,
            "estimated_revenue": estimated_revenue,
            "new_balance": wallet.balance,
        }
    
    def _get_rate_to_usd(
        self,
        currency_code: str
    ) -> Optional[float]:
        """Получает курс валюты к USD."""
        if currency_code == "USD":
            return 1.0
        
        rates_data = self.db.get_rates()
        rate_key = f"{currency_code}_USD"
        
        pair_data = rates_data.get("pairs", {}).get(rate_key)
        if pair_data:
            return pair_data["rate"]
        
        return None
    
    def _record_transaction(
        self,
        user_id: int,
        transaction_type: str,
        currency_code: str,
        amount: float,
        rate: Optional[float],
        value: float
    ) -> None:
        """Записывает транзакцию в историю."""
        transactions = self.db.get_transactions()
        
        transaction = {
            "user_id": user_id,
            "type": transaction_type,
            "currency_code": currency_code,
            "amount": amount,
            "rate": rate,
            "value_usd": value,
            "timestamp": get_current_timestamp(),
        }
        
        transactions.append(transaction)
        self.db.save_transactions(transactions)


class RatesService:
    """Сервис для работы с курсами валют."""
    
    def __init__(self) -> None:
        self.db = DatabaseManager()
        self.settings = SettingsLoader()
    
    def get_rate(
        self,
        from_code: str,
        to_code: str
    ) -> Dict[str, Any]:
        """Получает курс между двумя валютами."""
        from valutatrade_hub.core.exceptions import ApiRequestError
        
        from_code = from_code.upper()
        to_code = to_code.upper()
        
        get_currency(from_code)
        get_currency(to_code)
        
        if from_code == to_code:
            return {
                "rate": 1.0,
                "updated_at": get_current_timestamp(),
                "reverse_rate": 1.0
            }
        
        rates_data = self.db.get_rates()
        rate_key = f"{from_code}_{to_code}"
        reverse_key = f"{to_code}_{from_code}"
        
        pair_data = rates_data.get("pairs", {}).get(rate_key)
        
        if pair_data:
            updated_at = pair_data.get("updated_at")
            rate = pair_data["rate"]
            reverse_rate = 1 / rate if rate != 0 else 0
            return {
                "rate": rate,
                "updated_at": updated_at,
                "reverse_rate": reverse_rate
            }
        
        reverse_pair_data = rates_data.get("pairs", {}).get(reverse_key)
        if reverse_pair_data:
            updated_at = reverse_pair_data.get("updated_at")
            reverse_rate = reverse_pair_data["rate"]
            rate = 1 / reverse_rate if reverse_rate != 0 else 0
            return {
                "rate": rate,
                "updated_at": updated_at,
                "reverse_rate": reverse_rate
            }
        
        raise ApiRequestError(
            f"Курс {from_code} → {to_code} недоступен. "
            f"Повторите попытку позже."
        )
