import json
import os
import tempfile
from typing import Any, List, Dict, Optional
from valutatrade_hub.infra.settings import SettingsLoader


class DatabaseManager:
    """Менеджер для управления JSON файлами."""
    
    _instance: Optional["DatabaseManager"] = None
    
    def __new__(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self.settings = SettingsLoader()
        self._ensure_data_dir()
        self._ensure_files()
        self._initialized = True
    
    def _ensure_data_dir(self) -> None:
        """Создает директорию data если её нет."""
        data_dir = self.settings.get("data_dir")
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def _ensure_files(self) -> None:
        """Создает файлы с начальными данными если их нет."""
        files: Dict[str, Any] = {
            self.settings.get("users_file"): [],
            self.settings.get("portfolios_file"): [],
            self.settings.get("rates_file"): {
                "pairs": {},
                "last_refresh": None
            },
            self.settings.get("exchange_rates_file"): [],
            self.settings.get("transactions_file"): [],
        }
        
        for filepath, default_content in files.items():
            if not os.path.exists(filepath):
                self._atomic_write(filepath, default_content)

    @staticmethod
    def _atomic_write(filepath: str, data: Any) -> None:
        """Атомарно записывает данные в файл."""
        dir_name = os.path.dirname(filepath)
        with tempfile.NamedTemporaryFile(
            mode="w", dir=dir_name, delete=False
        ) as tmp_file:
            json.dump(data, tmp_file, indent=2, ensure_ascii=False)
            tmp_name = tmp_file.name
        
        os.replace(tmp_name, filepath)

    @staticmethod
    def read_json(filepath: str) -> Optional[Any]:
        """Читает JSON файл."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None
    
    def write_json(self, filepath: str, data: Any) -> None:
        """Записывает данные в JSON файл."""
        self._atomic_write(filepath, data)
    
    def get_users(self) -> List[Dict[str, Any]]:
        """Возвращает список пользователей."""
        return self.read_json(self.settings.get("users_file")) or []
    
    def save_users(self, users: List[Dict[str, Any]]) -> None:
        """Сохраняет список пользователей."""
        self.write_json(self.settings.get("users_file"), users)
    
    def get_portfolios(self) -> List[Dict[str, Any]]:
        """Возвращает список портфелей."""
        return (
            self.read_json(self.settings.get("portfolios_file")) or []
        )
    
    def save_portfolios(
        self,
        portfolios: List[Dict[str, Any]]
    ) -> None:
        """Сохраняет список портфелей."""
        self.write_json(
            self.settings.get("portfolios_file"),
            portfolios
        )
    
    def get_rates(self) -> Dict[str, Any]:
        """Возвращает курсы валют."""
        return self.read_json(self.settings.get("rates_file")) or {
            "pairs": {},
            "last_refresh": None,
        }
    
    def save_rates(self, rates: Dict[str, Any]) -> None:
        """Сохраняет курсы валют."""
        self.write_json(self.settings.get("rates_file"), rates)
    
    def get_exchange_rates_history(self) -> List[Dict[str, Any]]:
        """Возвращает историю курсов валют."""
        return (
            self.read_json(
                self.settings.get("exchange_rates_file")
            ) or []
        )
    
    def save_exchange_rates_history(
        self,
        history: List[Dict[str, Any]]
    ) -> None:
        """Сохраняет историю курсов валют."""
        self.write_json(
            self.settings.get("exchange_rates_file"),
            history
        )
    
    def get_transactions(self) -> List[Dict[str, Any]]:
        """Возвращает историю транзакций."""
        return (
            self.read_json(self.settings.get("transactions_file")) or []
        )
    
    def save_transactions(
        self,
        transactions: List[Dict[str, Any]]
    ) -> None:
        """Сохраняет историю транзакций."""
        self.write_json(
            self.settings.get("transactions_file"),
            transactions
        )
