1. Ревью. Оптимизация производительности с помощью кэширования

```
services/data-service/src/app/data_sources/alembic/versions/330c0faceaed_add_products_table.py
0 → 100644
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('products',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column(
        'flow_type',
        sa.Enum('repeater',
                'pioneer',
                name='flow_type'
        ),
        nullable=False
    ),

    Comment on lines +23 to +30
    Daniil Manujlov
    Daniil Manujlov
    @dmanujlov 2 weeks ago
    Owner 

Не смотря на то, что запрос продуктов теперь закэширован, продукты из БД запрашиваются чаще по flow, а значит создать индекс по этому полю будет являться хорошей практикой

```

```
services/data-service/src/tests/integration/test_get_products.py
0 → 100644

@pytest.mark.asyncio
async def test_get_repeater_products(async_test_client_with_products: AsyncClient):
    """Проверяет фильтрацию по flow_type=repeater."""
    expected = {'PrimeCredit', 'AdvantagePlus', 'LoyaltyLoan'}

    response = await async_test_client_with_products.get(
        '/api/v1/products',
        params={'flow_type': FlowType.repeater.value}
    )
    data = response.json()
    names = {item['name'] for item in data}

    assert response.status_code == 200
    assert len(data) == 3
    assert names == expected

    Comment on lines +21 to +52
    Daniil Manujlov
    Daniil Manujlov
    @dmanujlov 2 weeks ago
    Owner 

есть, например, два очень похожих теста test_get_pioneer/repeater_products, чтобы не дублировать код используй pytest.mark.parametrize, это очень удобный инструмент, который улучшает читаемость и поддерживаемость кода. Примерно вот так мог бы выглядеть этот тест с использованием pytest.mark.parametrize:

@pytest.mark.parametrize(
    ('flow_type', 'expected'),
    [
        pytest.param(
            FlowType.pioneer,
            {'ConsumerLoan', 'QuickMoney', 'MicroLoan'},
            id='get pioneer products',
        ),
        pytest.param(
            FlowType.repeater,
            {'ConsumerLoan', 'QuickMoney', 'MicroLoan'},
            id='get repeater products',
        ),
    ],
)
async def test_get_products_by_flow_type(flow_type, expected):
```

```
services/flow-selection-service/src/app/external/redis/client.py
0 → 100644
                key,
                json.dumps(value, ensure_ascii=False),
                ex=self._ttl
            )

        except Exception as e:
            logger.warning(f'Redis недоступен при SET-{key}: {e}')

    async def delete(self, key: str) -> None:
        """Удалить значение по ключу."""
        if not self._client:
            return
        try:
            await self._client.delete(key)
        except Exception as e:
                logger.warning(f'Redis недоступен при DELETE-{key}: {e}')

    Daniil Manujlov
    Daniil Manujlov
    @dmanujlov 2 weeks ago
    Owner 

молодец, что вынес взаимодействие с redis в отдельный класс RedisClient. Следи за отступами (относится ко всему репозиторию) и предложил бы data_service_client.py и redis_client.py положить рядом в папке external, по смыслу они очень схожи
```

```
services/flow-selection-service/src/app/services/product_service.py

        cache_key = f'products:{flow_type}'

        try:
            products = await self.cache.get(cache_key)
        except Exception:
            products = None

        if products is not None:
            return FlowResponse(flow_type=flow_type, available_products=products)

        products = await self.repository.get_products(flow_type)

        await self.cache.set(cache_key, [p.model_dump(mode='json') for p in products])

        return FlowResponse(flow_type=flow_type, available_products=products)

    Comment on lines +31 to 46
    Daniil Manujlov
    Daniil Manujlov
    @dmanujlov 2 weeks ago
    Owner 

здесь всё супер, можно писать еще logger.info, чтобы отслеживать ход выполнения программы
```

2. Ревью. Интеграция инструментов мониторинга 

```
services/scoring-service/src/app/config/config.py
        """Возвращает полный URL брокера Kafka."""
        return f'{self.host}:{self.port}'

class LoggingConfig(BaseModel):
    level: str = Field(..., alias='level')
    format: str = Field(..., alias='format')


class PrometheusConfig(BaseModel):
    enabled: bool = Field(..., alias='enabled')
    scrape_interval: int = Field(..., alias='scrape_interval')


class JaegerConfig(BaseModel):
    enabled: bool = Field(..., alias='enabled')
    endpoint: str = Field(..., alias='endpoint')

    Comment on lines +34 to +46
    Igor Ishchenko
    Igor Ishchenko
    @ishchenko 1 week ago
    Owner 

а нужны ли алиасы во всех полях этих моделей, если нейминг совпадает?
```

```
services/flow-selection-service/src/app/config/prod.yaml
  host: "0.0.0.0"
  port: 8000
  debug: false
  title: "flow-selection-service"

    Igor Ishchenko
    Igor Ishchenko
    @ishchenko 1 week ago
    Owner 

если это название используется в трейсах, то хорошо бы сделать его уникальным, добавив, например ФИО, а то трейсы могут путаться с сервисами других студентов.
```

```
services/common/common/core/tracing.py
0 → 100644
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

    Igor Ishchenko
    Igor Ishchenko
    @ishchenko 1 week ago
    Owner 

для учебного сервиса это может быть не важно, но в реальном проекте хорошо было бы подумать о частоте сэмплирования, что не нагружать систему. Сохранять, например, только 10 процентов запросов (sample_rate=0.1). Настроить можно тут же, при инициализации этого класса в параметре sampler.
```

```
services/common/common/middleware/metrics.py
0 → 100644
student = os.getenv('USERNAME', '')


def generate_request_id() -> str:
    """
    Генерирует короткий request_id в формате: a73e1a9820058365
    
    Использует первые 16 символов UUID без дефисов.
    
    Returns:
        str: 16-символьная hex строка
    """
    return uuid.uuid4().hex[:16]


async def metrics_middleware(request: Request, call_next, service_name: str):

    Igor Ishchenko
    Igor Ishchenko
    @ishchenko 1 week ago
    Owner 

Аналогично и для метрик. Собирать метрики для эндпоинта метрик как будто бы излишне, можно в этом middleware исключать ненужные эндпоинты.
```