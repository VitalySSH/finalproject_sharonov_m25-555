from typing import Dict, List, Tuple, Optional, Any
from valutatrade_hub.logging_config import logger
from valutatrade_hub.core.exceptions import ApiRequestError
from valutatrade_hub.parser_service.api_clients import BaseApiClient
from valutatrade_hub.parser_service.storage import RatesStorage


class RatesUpdater:
    """Класс для обновления курсов валют."""
    
    def __init__(
        self,
        clients: Dict[str, BaseApiClient],
        storage: RatesStorage
    ) -> None:
        self.clients = clients
        self.storage = storage
    
    def run_update(
        self,
        source_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """Запускает обновление курсов."""
        logger.info("UPDATE RATES")
        
        all_rates: Dict[str, float] = {}
        successful_sources: List[str] = []
        failed_sources: List[Tuple[str, str]] = []
        
        for client_name, client in self.clients.items():
            if source_filter and client_name != source_filter:
                continue
            
            try:
                logger.info(f"FETCH RATES source={repr(client_name)}")
                rates = client.fetch_rates()
                all_rates.update(rates)
                successful_sources.append(client_name)
                logger.info(
                    f"FETCH_RATES source={repr(client_name)} "
                    f"count={len(rates)}"
                )
            except ApiRequestError as e:
                failed_sources.append((client_name, str(e)))
                logger.error(
                    f"FETCH_RATES source={repr(client_name)} "
                    f"error={repr(str(e))}"
                )
            except Exception as e:
                failed_sources.append((client_name, str(e)))
                logger.error(
                    f"FETCH_RATES source={repr(client_name)} "
                    f"error={repr(str(e))}"
                )
        
        if all_rates:
            source_names = ", ".join(successful_sources)
            self.storage.save_rates(all_rates, source_names)
            logger.info(
                f"SAVE_RATES "
                f"count={len(all_rates)} sources={repr(source_names)}"
            )
        
        logger.info(
            f"UPDATE_RATES "
            f"successful={len(successful_sources)} "
            f"failed={len(failed_sources)}"
        )
        
        return {
            "total_rates": len(all_rates),
            "successful_sources": successful_sources,
            "failed_sources": failed_sources,
        }
