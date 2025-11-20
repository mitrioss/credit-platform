from common.core.tracing import get_tracer
from common.types.enums import FlowType
from opentelemetry import trace

from app.api.v1.schemas.schema import FlowResponse
from app.data_sources.protocols.cache import CacheProtocol
from app.data_sources.protocols.repository import RepositoryProtocol

tracer = get_tracer()


class ProductService:
    """Определяет подходящие продукты для клиента, используя репозиторий и кэш."""

    def __init__(
            self,
            repository: RepositoryProtocol,
            cache: CacheProtocol,
        ):
        """Сохраняет зависимости для работы с репозиторием и кэшем."""
        self.repository = repository
        self.cache = cache

    @tracer.start_as_current_span('get_products_for_phone')
    async def get_products(self, phone: str) -> FlowResponse:
        """Подбирает продукты и тип клиента, используя репозиторий и кэш.

        Новый клиент (не найден по номеру телефона) получает продукты `pioneer`,
        повторный — продукты `repeater`. Если данные найдены в кэше, они
        возвращаются без обращения к репозиторию.
        """

        span = trace.get_current_span()
        span.set_attribute('phone', phone)

        if await self.repository.get_user_by_phone(phone) is None:
            flow_type = FlowType.pioneer
        else:
            flow_type = FlowType.repeater

        span.set_attribute('flow_type', flow_type.value)

        cache_key = f'products:{flow_type}'

        try:
            products = await self.cache.get(cache_key)
        except Exception:
            products = None

        if products is not None:
            span.set_attribute('products_source', 'cache')
            return FlowResponse(flow_type=flow_type, available_products=products)

        products = await self.repository.get_products(flow_type)
        span.set_attribute('products_source', 'repository')

        await self.cache.set(cache_key, [p.model_dump(mode='json') for p in products])

        return FlowResponse(flow_type=flow_type, available_products=products)
