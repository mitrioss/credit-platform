from fastapi import APIRouter, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

metric_router = APIRouter(tags=['metrics'])

@metric_router.get('/metrics')
async def metrics() -> Response:
        """Возвращает метрики Prometheus"""

        return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
