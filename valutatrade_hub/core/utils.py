from datetime import datetime
from typing import Any, Optional


def validate_currency_code(code: Any) -> bool:
    """Проверяет корректность кода валюты."""
    if not code or not isinstance(code, str):
        return False
    code_upper = code.upper()
    return (
        2 <= len(code_upper) <= 5
        and code_upper.isalpha()
        and " " not in code_upper
    )


def validate_amount(amount: Any) -> bool:
    """Проверяет корректность суммы."""
    if not isinstance(amount, (int, float)):
        return False
    return amount > 0


def format_currency(amount: float, code: str) -> str:
    """Форматирует сумму с кодом валюты."""
    return f"{amount:.4f} {code}"


def get_current_timestamp() -> str:
    """Возвращает текущую метку времени в ISO формате."""
    return datetime.now().isoformat()


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """Парсит строку в datetime объект."""
    try:
        return datetime.fromisoformat(timestamp_str)
    except (ValueError, TypeError):
        return None
