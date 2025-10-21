from common.schemas.product import Product

from app.api.v1.schemas.decision import DecisionResponse, DecisionType
from app.api.v1.schemas.user import User
from app.data_sources.protocols.user_repository_protocol import UserRepositoryProtocol
from app.services.scoring_users import PioneerScoringService, RepeaterScoringService


class UserNotFoundError(Exception):
    """Исключение, выбрасываемое когда пользователь не найден или не создан."""


class ScoringService:
    """Верхний слой — управляет скорингом и операциями с репозиторием.

    Args:
        user_repository (UserRepositoryProtocol): Реализация протокола доступа к
            данным пользователей.
    """

    def __init__(self, user_repository: UserRepositoryProtocol):
        """Инициализирует сервис скоринга с конкретным репозиторием."""
        self.user_repository = user_repository

    def pioneer_scoring(self, user: User, products: list[Product]) -> DecisionResponse:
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

        if not product:
            return DecisionResponse(decision=DecisionType.rejected)

        user_id = self.user_repository.add_user(user)
        user_obj = self.user_repository.get_user_by_id(user_id)
        if user_obj is None:
            raise UserNotFoundError('Ошибка при создании пользователя')

        self.user_repository.add_loan_record(user_obj, product)
        return DecisionResponse(decision=DecisionType.accepted, product=product)

    def repeater_scoring(self, phone: str, products: list[Product]) -> DecisionResponse:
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
        user = self.user_repository.get_user_by_phone(phone)
        if not user:
            raise UserNotFoundError('Пользователь не найден')

        loan_records = self.user_repository.get_user_loan_records_by_phone(phone)
        scorer = RepeaterScoringService(user, products, loan_records)
        product = scorer.score()

        if not product:
            return DecisionResponse(decision=DecisionType.rejected)

        self.user_repository.add_loan_record(user, product)
        return DecisionResponse(decision=DecisionType.accepted, product=product)
