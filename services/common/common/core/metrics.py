from prometheus_client import Counter, Histogram, Gauge


# HTTP метрики
http_requests_total = Counter(
    'http_requests_total',
    'Общее количество HTTP запросов',
    ['method', 'endpoint', 'status', 'service', 'student']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'Время обработки HTTP запросов в секундах',
    ['method', 'endpoint', 'service', 'student'],
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0]
)

# Метрики состояния приложения
app_info = Gauge(
    'app_info',
    'Информация о приложении',
    ['version', 'service']
)

app_live_status = Gauge(
    'app_live_status',
    'Статус здоровья приложения (1 = live, 0 = not live)'
)

app_ready_status = Gauge(
    'app_ready_status',
    'Статус готовности приложения (1 = ready, 0 = not ready)'
)

# Метрики межсервисных вызовов
external_service_calls_total = Counter(
    'external_service_calls_total',
    'Количество вызовов внешних сервисов',
    ['service_name', 'method', 'endpoint', 'status']
)


def init_service_metrics(service_name: str, version: str = "1.0.0") -> None:
    """Инициализация метрик при запуске сервиса."""
    app_info.labels(version=version, service=service_name).set(1)
    app_live_status.set(1)
    app_ready_status.set(1)


def shutdown_service_metrics() -> None:
    """Обновление метрик при остановке сервиса."""
    app_live_status.set(0)
    app_ready_status.set(0)
