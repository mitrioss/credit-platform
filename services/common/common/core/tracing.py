import os
import logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.aiokafka import AIOKafkaInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor


logger = logging.getLogger(__name__)


def setup_tracing(service_name: str, enabled: bool):
    """
    Настройка OpenTelemetry трейсинга для сервиса.
    Если enabled = False → трейсинг не настраивается.
    
    Args:
        service_name: Имя сервиса для идентификации в Jaeger
    """
    if not enabled:
        logger.info("⚠️ OpenTelemetry отключён (enabled = False)")
        return
    
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://jaeger:4318")
    
    resource = Resource(attributes={
        SERVICE_NAME: service_name
    })
    
    provider = TracerProvider(resource=resource)
    otlp_exporter = OTLPSpanExporter(
        endpoint=f"{otlp_endpoint}/v1/traces"
    )
    processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(processor)
    trace.set_tracer_provider(provider)
    
    logger.info(f"OpenTelemetry трейсинг настроен: {otlp_endpoint}, service: {service_name}")
    
    return trace.get_tracer(__name__)

def instrument_fastapi(app) -> None:
    """Инструментация FastAPI приложения для автоматического трейсинга."""
    FastAPIInstrumentor.instrument_app(app)

def instrument_httpx() -> None:
    """Инструментация httpx клиента для трейсинга HTTP запросов."""
    HTTPXClientInstrumentor().instrument()

def instrument_sqlalchemy(engine) -> None:
    """Инструментация SQLAlchemy двигателя для трейсинга SQL запросов."""
    SQLAlchemyInstrumentor().instrument(
        engine=engine.sync_engine,
        enable_commenter=True,
        commenter_options={},
    )

def instrument_redis() -> None:
    """Инструментация Redis клиента для трейсинга Redis запросов."""
    RedisInstrumentor().instrument()

def instrument_kafka() -> None:
    """Инструментация AIOKafka клиента для трейсинга Kafka запросов."""
    AIOKafkaInstrumentor().instrument()

def get_tracer(name: str | None = None) -> trace.Tracer:
    """Получить tracer для ручного создания spans."""
    return trace.get_tracer(__name__)
