import functools
from typing import Any, Callable
from valutatrade_hub.logging_config import logger


def log_action(action_type: str) -> Callable:
    """Декоратор для логирования действий пользователей."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                result = func(*args, **kwargs)
                
                log_data = {
                    "action": action_type,
                    "result": "OK"
                }
                
                if "user_id" in kwargs:
                    log_data["user_id"] = kwargs["user_id"]
                elif len(args) > 0 and hasattr(args[0], "user_id"):
                    log_data["user_id"] = args[0].user_id
                
                if "currency_code" in kwargs:
                    log_data["currency"] = kwargs["currency_code"]
                if "amount" in kwargs:
                    log_data["amount"] = kwargs["amount"]
                
                log_message = " ".join(
                    [f"{k}={repr(v)}" for k, v in log_data.items()]
                )
                logger.info(log_message)
                
                return result
            except Exception as e:
                log_data = {
                    "action": action_type,
                    "result": "ERROR",
                    "error_type": type(e).__name__,
                    "error_message": str(e)
                }
                
                if "user_id" in kwargs:
                    log_data["user_id"] = kwargs["user_id"]
                if "currency_code" in kwargs:
                    log_data["currency"] = kwargs["currency_code"]
                if "amount" in kwargs:
                    log_data["amount"] = kwargs["amount"]
                
                log_message = " ".join(
                    [f"{k}={repr(v)}" for k, v in log_data.items()]
                )
                logger.error(log_message)
                
                raise
        return wrapper
    return decorator
