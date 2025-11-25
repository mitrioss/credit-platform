class ClientHttpError(Exception):
    """Ошибка при получении HTTP-ответа с кодом >= 400"""
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"HTTP {status_code}: {message}")

class ClientConnectionError(Exception):
    """Ошибка подключения (таймаут, DNS, сетевая проблема и т.д.)"""
    pass

class UserNotFoundError(Exception):
    """Пользователь не найден"""
    pass

class DataServiceUnavailableError(Exception):
    """Сервис данных недоступен"""
    pass

class AntifraudServiceUnavailableError(Exception):
    """Сервис данных недоступен"""
    pass

class CacheUnavailableError(Exception):
    """Сервис кэширования недоступен"""
    pass
