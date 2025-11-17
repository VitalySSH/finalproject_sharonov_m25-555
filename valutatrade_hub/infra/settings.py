from typing import Any, Optional, Dict


class SettingsLoader:
    """Класс для загрузки и хранения конфигурации."""
    
    _instance: Optional["SettingsLoader"] = None
    
    def __new__(cls) -> "SettingsLoader":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._settings: Dict[str, Any] = {
            "data_dir": "data",
            "users_file": "data/users.json",
            "portfolios_file": "data/portfolios.json",
            "rates_file": "data/rates.json",
            "exchange_rates_file": "data/exchange_rates.json",
            "transactions_file": "data/transactions.json",
            "rates_ttl_seconds": 300,
            "default_base_currency": "USD",
            "log_dir": "logs",
            "log_file": "logs/actions.log",
            "log_level": "INFO",
        }
        self._initialized = True
    
    def get(self, key: str, default: Any = None) -> Any:
        """Получает значение настройки по ключу."""
        return self._settings.get(key, default)
    
    def reload(self) -> None:
        """Перезагружает настройки."""
        self._initialized = False
        self.__init__()
