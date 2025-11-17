from abc import ABC, abstractmethod
from typing import List
from valutatrade_hub.core.exceptions import CurrencyNotFoundError


class Currency(ABC):
    """Абстрактный базовый класс валют."""
    
    def __init__(self, name: str, code: str) -> None:
        if (
            not code
            or not code.isupper()
            or not (2 <= len(code) <= 5)
            or " " in code
        ):
            raise ValueError(
                "Код валюты должен быть в верхнем регистре, "
                "2-5 символов, без пробелов"
            )
        if not name or not name.strip():
            raise ValueError("Название валюты не может быть пустым")
        
        self.name = name
        self.code = code
    
    @abstractmethod
    def get_display_info(self) -> str:
        """Возвращает строковое представление валюты."""
        raise NotImplementedError()


class FiatCurrency(Currency):
    """Фиатная валюта."""
    
    def __init__(
        self,
        name: str,
        code: str,
        issuing_country: str
    ) -> None:
        super().__init__(name, code)
        self.issuing_country = issuing_country
    
    def get_display_info(self) -> str:
        """Возвращает информацию о фиатной валюте."""
        return (
            f"[FIAT] {self.code} — {self.name} "
            f"(Issuing: {self.issuing_country})"
        )


class CryptoCurrency(Currency):
    """Криптовалюта."""
    
    def __init__(
        self,
        name: str,
        code: str,
        algorithm: str,
        market_cap: float
    ) -> None:
        super().__init__(name, code)
        self.algorithm = algorithm
        self.market_cap = market_cap
    
    def get_display_info(self) -> str:
        """Возвращает информацию о криптовалюте."""
        return (
            f"[CRYPTO] {self.code} — {self.name} "
            f"(Algo: {self.algorithm}, MCAP: {self.market_cap:.2e})"
        )


_CURRENCY_REGISTRY = {
    "USD": FiatCurrency("US Dollar", "USD", "United States"),
    "EUR": FiatCurrency("Euro", "EUR", "Eurozone"),
    "GBP": FiatCurrency("British Pound", "GBP", "United Kingdom"),
    "RUB": FiatCurrency("Russian Ruble", "RUB", "Russia"),
    "BTC": CryptoCurrency("Bitcoin", "BTC", "SHA-256", 1.12e12),
    "ETH": CryptoCurrency("Ethereum", "ETH", "Ethash", 4.5e11),
    "SOL": CryptoCurrency("Solana", "SOL", "Proof of History", 8.0e10),
}


def get_currency(code: str) -> Currency:
    """Возвращает валюту по коду."""
    code_upper = code.upper()
    if code_upper not in _CURRENCY_REGISTRY:
        raise CurrencyNotFoundError(code)
    return _CURRENCY_REGISTRY[code_upper]


def get_supported_currencies() -> List[str]:
    """Возвращает список поддерживаемых валют."""
    return list(_CURRENCY_REGISTRY.keys())
