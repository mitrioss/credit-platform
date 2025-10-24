from common.exceptions.exception import UserNotFoundError
from common.schemas.product import Product
from common.schemas.user import User
from common.system.middleware import logger

from app.api.v1.schemas.decision import DecisionResponse, DecisionType
from app.data_sources.protocols.repository import DataRepositoryProtocol
from app.external.kafka.events import EventFactory
from app.external.kafka.producer import KafkaProducer
from app.services.scoring_users import PioneerScoringService, RepeaterScoringService


class ScoringService:
    """Верхний слой — управляет скорингом и операциями с репозиторием.

    Args:
        repository (DataRepositoryProtocol): Реализация протокола доступа к
            данным пользователей.
    """

    def __init__(self, repository: DataRepositoryProtocol, producer: KafkaProducer):
        """Инициализирует сервис скоринга с конкретным репозиторием."""
        self.repository = repository
        self.producer = producer

    async def pioneer_scoring(
            self, user:
            User, products:
            list[Product]
    ) -> DecisionResponse:
        """Выполняет скоринг для новых пользователей (pioneer).

        Алгоритм:
        1. Создаёт `PioneerScoringService` и пытается подобрать продукт.
        2. При отсутствии подходящего продукта возвращает отказ `DecisionType.rejected`.
        3. При успешном подборе: добавляет пользователя в репозиторий, получает
           созданный объект пользователя и записывает запись о займе.

        Args:
            user (User): DTO пользователя с необходимыми полями для скоринга.
            products (list[Product]): Список доступных продуктовых предложений.

        Returns:
            DecisionResponse: Результат скоринга с типом решения и, при принятии,
            выбранным продуктом.

        Raises:
            UserNotFoundError: Если после добавления пользователя полученный объект
                не найден в репозитории (ошибка сохранения/чтения).
        """
        scorer = PioneerScoringService(user, products)
        product = scorer.score()

        if product:
            event = EventFactory.pioneer_accepted(user, product)
            try:
                await self.producer.send(event, key=user.phone)
            except Exception as e:
                logger.exception(f'Ошибка при отправке {user.phone}: {e}')
            return DecisionResponse(decision=DecisionType.accepted, product=product)
        return DecisionResponse(decision=DecisionType.rejected)

    async def repeater_scoring(
            self,
            phone: str,
            products: list[Product]
    ) -> DecisionResponse:
        """Выполняет скоринг для повторных пользователей (repeater).

        Алгоритм:
        1. Загружает пользователя по телефону; если пользователь не найден — исключение.
        2. Получает историю займов по телефону и создаёт `RepeaterScoringService`.
        3. Выполняет скоринг, при успехе добавляет запись о займе и возвращает
           решение об одобрении с продуктом.

        Args:
            phone (str): Телефонный номер пользователя.
            products (list[Product]): Список доступных продуктов.

        Returns:
            DecisionResponse: Результат скоринга.

        Raises:
            UserNotFoundError: Если пользователь по телефону не найден.
        """
        user_data = await self.repository.get_user_data(phone)
        if not user_data:
            raise UserNotFoundError('Пользователь не найден')

        user, loan_records = user_data
        scorer = RepeaterScoringService(user, products, loan_records)
        product = scorer.score()

        if product:
            event = EventFactory.repeater_accepted(phone, product)
            try:
                await self.producer.send(event, key=phone)
            except Exception as e:
                logger.exception(f'Ошибка при отправке {phone}: {e}')
            return DecisionResponse(decision=DecisionType.accepted, product=product)

        return DecisionResponse(decision=DecisionType.rejected)
