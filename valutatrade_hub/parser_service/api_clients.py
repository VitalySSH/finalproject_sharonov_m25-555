from abc import ABC, abstractmethod
from typing import Dict
import requests
from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.config import ParserConfig


class BaseApiClient(ABC):
    """Базовый класс для API клиентов."""
    
    @abstractmethod
    def fetch_rates(self) -> Dict[str, float]:
        """Получает курсы валют."""
        raise NotImplementedError()


class CoinGeckoClient(BaseApiClient):
    """Клиент для CoinGecko API."""
    
    def __init__(self, config: ParserConfig) -> None:
        self.config = config
    
    def fetch_rates(self) -> Dict[str, float]:
        """Получает курсы криптовалют от CoinGecko."""
        crypto_ids = [
            self.config.CRYPTO_ID_MAP[code]
            for code in self.config.CRYPTO_CURRENCIES
        ]
        ids_str = ",".join(crypto_ids)
        
        url = f"{self.config.COINGECKO_URL}?ids={ids_str}&vs_currencies=usd"
        
        try:
            response = requests.get(
                url,
                timeout=self.config.REQUEST_TIMEOUT
            )
            
            if response.status_code == 429:
                raise ApiRequestError(
                    "Превышен лимит запросов к CoinGecko"
                )
            
            if response.status_code != 200:
                raise ApiRequestError(
                    f"CoinGecko вернул статус {response.status_code}"
                )
            
            data = response.json()
            rates = {}
            
            for code in self.config.CRYPTO_CURRENCIES:
                crypto_id = self.config.CRYPTO_ID_MAP[code]
                if crypto_id in data and "usd" in data[crypto_id]:
                    rates[f"{code}_USD"] = data[crypto_id]["usd"]
            
            return rates
        
        except requests.exceptions.Timeout:
            raise ApiRequestError(
                "Таймаут при обращении к CoinGecko"
            )
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(
                f"Ошибка сети при обращении к CoinGecko: {str(e)}"
            )


class ExchangeRateApiClient(BaseApiClient):
    """Клиент для ExchangeRate API."""
    
    def __init__(self, config: ParserConfig) -> None:
        self.config = config
    
    def fetch_rates(self) -> Dict[str, float]:
        """Получает курсы фиатных валют от ExchangeRate API."""
        if not self.config.EXCHANGERATE_API_KEY:
            raise ApiRequestError(
                "API ключ ExchangeRate-API не установлен"
            )
        
        url = (
            f"{self.config.EXCHANGERATE_API_URL}/"
            f"{self.config.EXCHANGERATE_API_KEY}/"
            f"latest/{self.config.BASE_CURRENCY}"
        )
        
        try:
            response = requests.get(
                url,
                timeout=self.config.REQUEST_TIMEOUT
            )
            
            if response.status_code == 401:
                raise ApiRequestError(
                    "Неверный API ключ ExchangeRate-API"
                )
            
            if response.status_code == 429:
                raise ApiRequestError(
                    "Превышен лимит запросов к ExchangeRate-API"
                )
            
            if response.status_code != 200:
                raise ApiRequestError(
                    f"ExchangeRate-API вернул статус "
                    f"{response.status_code}"
                )
            
            data = response.json()
            
            if data.get("result") != "success":
                raise ApiRequestError(
                    "ExchangeRate-API вернул ошибку"
                )
            
            rates_data = data.get("rates") or data.get("conversion_rates") or {}
            rates = {}
            
            for code in self.config.FIAT_CURRENCIES:
                if code in rates_data:
                    rates[f"{code}_USD"] = rates_data[code]
            
            return rates
        
        except requests.exceptions.Timeout:
            raise ApiRequestError(
                "Таймаут при обращении к ExchangeRate-API"
            )
        except requests.exceptions.RequestException as e:
            raise ApiRequestError(
                f"Ошибка сети при обращении к "
                f"ExchangeRate-API: {str(e)}"
            )
