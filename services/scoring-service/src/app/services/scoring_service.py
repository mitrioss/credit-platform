import logging

from common.core.tracing import get_tracer
from common.exceptions.exception import (
    AntifraudServiceUnavailableError,
    UserNotFoundError,
)
from common.schemas.product import Product
from common.schemas.user import User
from opentelemetry import trace

from app.api.v1.schemas.decision import DecisionResponse, DecisionType
from app.data_sources.protocols.repository import DataRepositoryProtocol
from app.external.kafka.events import EventFactory
from app.external.kafka.producer import KafkaProducer
from app.services.antifraud_service import AntifraudService
from app.services.scorer.pioneer import PioneerScorer
from app.services.scorer.repeater import RepeaterScorer

logger = logging.getLogger(__name__)
tracer = get_tracer()

class ScoringService:
    """Верхний слой — управляет скорингом и операциями с репозиторием."""

    def __init__(
            self,
            repository: DataRepositoryProtocol,
            pioneer_scorer: PioneerScorer,
            repeater_scorer: RepeaterScorer,
            antifraud_service: AntifraudService,
            producer: KafkaProducer,
    ):
        self.repository = repository
        self.pioneer_scorer = pioneer_scorer
        self.repeater_scorer = repeater_scorer
        self.producer = producer
        self.antifraud_service = antifraud_service

    @tracer.start_as_current_span('pioneer_scoring')
    async def pioneer_scoring(
            self,
            user: User,
            products: list[Product]
    ) -> DecisionResponse:
        """Выполняет скоринг для новых пользователей (pioneer)."""

        logger.info(f'[PIONEER] Start scoring for phone={user.phone}')

        span = trace.get_current_span()
        span.set_attribute('user.phone', user.phone)

        try:
            allowed = await self.antifraud_service.check_pioneer(user)
        except AntifraudServiceUnavailableError:
            logger.exception(f'[PIONEER] Antifraud unavailable for {user.phone}')
            raise

        if not allowed:
            logger.info(f'[PIONEER] Rejected by antifraud: {user.phone}')
            return DecisionResponse(decision=DecisionType.rejected)

        product = self.pioneer_scorer.score_and_select_product(user, products)

        span.set_attribute('product.selected', bool(product))

        if product:
            event = EventFactory.pioneer_accepted(user, product)

            try:
                span.add_event('event_sent')
                logger.info(f'[PIONEER] Event sent to kafka for {user.phone}')
                await self.producer.send(event, key=user.phone)

            except Exception:
                logger.exception(f'[PIONEER] Kafka send failed for {user.phone}')

            return DecisionResponse(decision=DecisionType.accepted, product=product)

        logger.info(f'[PIONEER] Scoring rejected for {user.phone}')

        return DecisionResponse(decision=DecisionType.rejected)


    @tracer.start_as_current_span('repeater_scoring')
    async def repeater_scoring(
            self,
            phone: str,
            products: list[Product]
    ) -> DecisionResponse:
        """Выполняет скоринг для повторных пользователей (repeater)."""

        logger.info(f'[REPEATER] Start scoring for phone={phone}')

        span = trace.get_current_span()
        span.set_attribute('phone', phone)

        user_data = await self.repository.get_user_data(phone)

        if not user_data:
            logger.warning(f'[REPEATER] User not found: {phone}')
            raise UserNotFoundError('Пользователь не найден')

        try:
            allowed = await self.antifraud_service.check_repeater(
                phone,
                user_data.profile,
            )

        except AntifraudServiceUnavailableError:
            logger.exception(f'[REPEATER] Antifraud unavailable for {phone}')
            raise

        if not allowed:
            return DecisionResponse(decision=DecisionType.rejected)

        product = self.repeater_scorer.score_and_select_product(user_data, products)

        span.set_attribute('product.selected', bool(product))

        if product:
            event = EventFactory.repeater_accepted(phone, product)

            try:
                span.add_event('event_sent')
                await self.producer.send(event, key=phone)

            except Exception:
                logger.exception(f'[REPEATER] Kafka send failed for {phone}')

            return DecisionResponse(decision=DecisionType.accepted, product=product)

        logger.info(f'[REPEATER] Scoring rejected: {phone}')

        return DecisionResponse(decision=DecisionType.rejected)
