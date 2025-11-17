from datetime import datetime
from typing import Dict
from valutatrade_hub.infra.database import DatabaseManager


class RatesStorage:
    """Класс для сохранения курсов валют."""
    
    def __init__(self) -> None:
        self.db = DatabaseManager()
    
    def save_rates(
        self,
        rates_dict: Dict[str, float],
        source: str
    ) -> None:
        """Сохраняет курсы валют."""
        timestamp = datetime.now().isoformat()
        
        rates_data = self.db.get_rates()
        if not rates_data:
            rates_data = {"pairs": {}, "last_refresh": None}
        
        for pair_key, rate_value in rates_dict.items():
            rates_data["pairs"][pair_key] = {
                "rate": rate_value,
                "updated_at": timestamp,
                "source": source,
            }
        
        rates_data["last_refresh"] = timestamp
        self.db.save_rates(rates_data)
        
        self._save_to_history(rates_dict, source, timestamp)
    
    def _save_to_history(
        self,
        rates_dict: Dict[str, float],
        source: str,
        timestamp: str
    ) -> None:
        """Сохраняет курсы в историю."""
        history = self.db.get_exchange_rates_history()
        
        for pair_key, rate_value in rates_dict.items():
            from_currency, to_currency = pair_key.split("_")
            
            record_id = f"{pair_key}_{timestamp}"
            
            record = {
                "id": record_id,
                "from_currency": from_currency,
                "to_currency": to_currency,
                "rate": rate_value,
                "timestamp": timestamp,
                "source": source,
            }
            
            history.append(record)
        
        self.db.save_exchange_rates_history(history)
