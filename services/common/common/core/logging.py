import logging
from contextvars import ContextVar
from pydantic import BaseModel


request_id_var: ContextVar[str] = ContextVar('request_id', default='system')


class RequestIdFilter(logging.Filter):
    """Фильтр для добавления request_id в логи."""
    def filter(self, record):
        record.request_id = request_id_var.get()
        return True


def setup_logging(log_config: BaseModel):
    """
    Настройка логирования.
    Принимает строго Pydantic BaseModel (например LoggingConfig).

    Приоритет: YAML конфигурация > значения по умолчанию.
    """
    if not isinstance(log_config, BaseModel):
        raise TypeError(
            f"log_config должен быть Pydantic BaseModel, а получено: {type(log_config)}"
        )

    log_level = getattr(log_config, "level", "INFO")
    log_format = getattr(
        log_config,
        "format",
        "%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s"
    )

    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
    )

    for handler in logging.root.handlers:
        handler.addFilter(RequestIdFilter())

    return logging.getLogger(__name__)