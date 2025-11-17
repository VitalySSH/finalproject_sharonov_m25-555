import time
import threading
from typing import Optional, Dict
from valutatrade_hub.logging_config import logger
from valutatrade_hub.parser_service.config import ParserConfig
from valutatrade_hub.parser_service.api_clients import (
    CoinGeckoClient,
    ExchangeRateApiClient,
    BaseApiClient
)
from valutatrade_hub.parser_service.storage import RatesStorage
from valutatrade_hub.parser_service.updater import RatesUpdater


class RatesScheduler:
    """Планировщик для автоматического обновления курсов."""
    
    def __init__(
        self,
        interval_seconds: Optional[int] = None
    ) -> None:
        self.config = ParserConfig()
        self.interval = (
            interval_seconds
            or self.config.UPDATE_INTERVAL_SECONDS
        )
        
        self.clients: Dict[str, BaseApiClient] = {
            "CoinGecko": CoinGeckoClient(self.config),
            "ExchangeRate-API": ExchangeRateApiClient(self.config),
        }
        
        self.storage = RatesStorage()
        self.updater = RatesUpdater(self.clients, self.storage)
        
        self.running = False
        self.thread: Optional[threading.Thread] = None
    
    def start(self) -> None:
        """Запускает планировщик."""
        if self.running:
            logger.warning("START SCHEDULER")
            return
        
        self.running = True
        self.thread = threading.Thread(
            target=self._run_loop,
            daemon=True
        )
        self.thread.start()
        logger.info(f"START_SCHEDULER interval_seconds={self.interval}")
    
    def stop(self) -> None:
        """Останавливает планировщик."""
        if not self.running:
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("STOP SCHEDULER")
    
    def _run_loop(self) -> None:
        """Цикл обновления курсов."""
        while self.running:
            try:
                self.updater.run_update()
            except Exception as e:
                logger.error(f"SCHEDULER UPDATE error={repr(str(e))}")
            
            time.sleep(self.interval)
