import hashlib
import secrets
from datetime import datetime
from typing import Dict, Optional
from valutatrade_hub.core.exceptions import InsufficientFundsError


class User:
    """Пользователь системы."""
    
    def __init__(
        self,
        user_id: int,
        username: str,
        hashed_password: str,
        salt: str,
        registration_date: str
    ) -> None:
        self._user_id = user_id
        self._username = username
        self._hashed_password = hashed_password
        self._salt = salt
        self._registration_date = registration_date
    
    @property
    def user_id(self) -> int:
        """Возвращает ID пользователя."""
        return self._user_id
    
    @property
    def username(self) -> str:
        """Возвращает имя пользователя."""
        return self._username
    
    @username.setter
    def username(self, value: str) -> None:
        """Устанавливает имя пользователя с валидацией."""
        if not value or not value.strip():
            raise ValueError("Имя не может быть пустым")
        self._username = value
    
    @property
    def registration_date(self) -> str:
        """Возвращает дату регистрации."""
        return self._registration_date
    
    @property
    def hashed_password(self) -> str:
        """Возвращает хешированный пароль."""
        return self._hashed_password
    
    @property
    def salt(self) -> str:
        """Возвращает соль."""
        return self._salt
    
    def get_user_info(self) -> Dict[str, any]:
        """Возвращает информацию о пользователе без пароля."""
        return {
            "user_id": self._user_id,
            "username": self._username,
            "registration_date": self._registration_date
        }
    
    def change_password(self, new_password: str) -> None:
        """Изменяет пароль пользователя."""
        if len(new_password) < 4:
            raise ValueError("Пароль должен быть не короче 4 символов")
        self._salt = secrets.token_hex(8)
        self._hashed_password = hashlib.sha256(
            (new_password + self._salt).encode()
        ).hexdigest()
    
    def verify_password(self, password: str) -> bool:
        """Проверяет правильность пароля."""
        return self._hashed_password == hashlib.sha256(
            (password + self._salt).encode()
        ).hexdigest()
    
    @staticmethod
    def create_new(
        user_id: int,
        username: str,
        password: str
    ) -> "User":
        """Создает нового пользователя с хешированным паролем."""
        if not username or not username.strip():
            raise ValueError("Имя не может быть пустым")
        if len(password) < 4:
            raise ValueError("Пароль должен быть не короче 4 символов")
        
        salt = secrets.token_hex(8)
        hashed_password = hashlib.sha256(
            (password + salt).encode()
        ).hexdigest()
        registration_date = datetime.now().isoformat()
        
        return User(
            user_id,
            username,
            hashed_password,
            salt,
            registration_date
        )


class Wallet:
    """Кошелек для хранения одной валюты."""
    
    def __init__(
        self,
        currency_code: str,
        balance: float = 0.0
    ) -> None:
        self.currency_code = currency_code
        self._balance = balance
    
    @property
    def balance(self) -> float:
        """Возвращает текущий баланс."""
        return self._balance
    
    @balance.setter
    def balance(self, value: float) -> None:
        """Устанавливает баланс с валидацией."""
        if not isinstance(value, (int, float)):
            raise ValueError("Баланс должен быть числом")
        if value < 0:
            raise ValueError("Баланс не может быть отрицательным")
        self._balance = float(value)
    
    def deposit(self, amount: float) -> None:
        """Пополняет баланс кошелька."""
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Сумма должна быть положительным числом")
        self._balance += amount
    
    def withdraw(self, amount: float) -> None:
        """Снимает средства с кошелька."""
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Сумма должна быть положительным числом")
        if amount > self._balance:
            raise InsufficientFundsError(
                self._balance,
                amount,
                self.currency_code
            )
        self._balance -= amount
    
    def get_balance_info(self) -> Dict[str, any]:
        """Возвращает информацию о балансе."""
        return {
            "currency_code": self.currency_code,
            "balance": self._balance
        }


class Portfolio:
    """Портфель пользователя со всеми кошельками."""
    
    def __init__(
        self,
        user_id: int,
        wallets: Optional[Dict[str, Wallet]] = None
    ) -> None:
        self._user_id = user_id
        self._wallets = wallets if wallets is not None else {}
    
    @property
    def user_id(self) -> int:
        """Возвращает ID пользователя."""
        return self._user_id
    
    @property
    def wallets(self) -> Dict[str, Wallet]:
        """Возвращает копию словаря кошельков."""
        return self._wallets.copy()
    
    def add_currency(self, currency_code: str) -> None:
        """Добавляет новую валюту в портфель."""
        currency_code = currency_code.upper()
        if currency_code in self._wallets:
            raise ValueError(
                f"Валюта {currency_code} уже есть в портфеле"
            )
        self._wallets[currency_code] = Wallet(currency_code)
    
    def get_wallet(self, currency_code: str) -> Optional[Wallet]:
        """Возвращает кошелек по коду валюты."""
        currency_code = currency_code.upper()

        return self._wallets.get(currency_code)
    
    def get_total_value(
        self,
        base_currency: str = "USD",
        exchange_rates: Optional[Dict[str, float]] = None
    ) -> float:
        """Вычисляет общую стоимость портфеля в базовой валюте."""
        if exchange_rates is None:
            exchange_rates = {}
        
        total = 0.0
        for currency_code, wallet in self._wallets.items():
            if currency_code == base_currency:
                total += wallet.balance
            else:
                rate_key = f"{currency_code}_{base_currency}"
                if rate_key in exchange_rates:
                    total += wallet.balance * exchange_rates[rate_key]
        
        return total
