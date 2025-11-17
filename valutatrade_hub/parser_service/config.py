import os
from dataclasses import dataclass, field
from typing import Tuple, Dict
from dotenv import load_dotenv

load_dotenv()

@dataclass
class ParserConfig:
    """Конфигурация для парсинга курсов валют."""
    
    EXCHANGERATE_API_KEY: str = os.getenv("EXCHANGERATE_API_KEY")
    
    COINGECKO_URL: str = (
        "https://api.coingecko.com/api/v3/simple/price"
    )
    EXCHANGERATE_API_URL: str = (
        "https://v6.exchangerate-api.com/v6"
    )
    
    BASE_CURRENCY: str = "USD"
    FIAT_CURRENCIES: Tuple[str, ...] = ("EUR", "GBP", "RUB")
    CRYPTO_CURRENCIES: Tuple[str, ...] = ("BTC", "ETH", "SOL")
    CRYPTO_ID_MAP: Dict[str, str] = field(default_factory=dict)
    
    RATES_FILE_PATH: str = "data/rates.json"
    HISTORY_FILE_PATH: str = "data/exchange_rates.json"
    
    REQUEST_TIMEOUT: int = 10
    UPDATE_INTERVAL_SECONDS: int = 300
    
    def __post_init__(self) -> None:
        """Инициализация после создания объекта."""
        if not self.CRYPTO_ID_MAP:
            self.CRYPTO_ID_MAP = {
                "BTC": "bitcoin",
                "ETH": "ethereum",
                "SOL": "solana",
            }
