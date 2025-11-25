import logging
from typing import Any

from common.schemas.data_request import UserDataRequest
from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile

from app.config_schema import KafkaConfig
from app.external.kafka.consumer import KafkaConsumer
from app.services.data_service import DataService

logger = logging.getLogger(__name__)


class ScoringServiceConsumer(KafkaConsumer):
    """
    Консьюмер для обработки событий от скорингового сервиса.

    Обрабатывает события:
      - `pioneer_accepted` — первое одобрение заявки (создание профиля + первый заем)
      - `repeater_accepted` — повторное одобрение (добавление нового займа)

    Делегирует обработку соответствующим методам и формирует корректный
    UserDataRequest для DataService.
    """

    def __init__(self, kafka_config: KafkaConfig, data_service: DataService) -> None:
        """
        Инициализирует консьюмера.

        Args:
            kafka_config (KafkaConfig): Конфигурация Kafka.
            data_service (DataService): Сервис работы с данными пользователя.
        """

        super().__init__(kafka_config)
        self._data_service = data_service

    async def handle_message(self, message_data: dict[str, Any]) -> None:
        """
        Определяет тип события и вызывает соответствующий обработчик.

        Args:
            message_data (dict[str, Any]): Данные сообщения.
        """

        version = message_data.get('version')
        if version != 1:
            logger.warning(f'Skipped message with unsupported version: {version}')

        event_type = message_data.get('event')
        phone = message_data.get('phone')

        if not isinstance(phone, str):
            logger.error(f'Skipping message: invalid phone field: {message_data}')
            return

        try:
            if event_type == 'pioneer_accepted':
                await self._handle_pioneer(message_data, phone)
            elif event_type == 'repeater_accepted':
                await self._handle_repeater(message_data, phone)
            else:
                logger.warning(f'Unknown scoring event: {event_type}')
        except Exception as e:
            logger.exception(f'Error while processing event '
                             f'{event_type} for {phone}: {e}')
            raise

    async def _handle_pioneer(self, data: dict[str, Any], phone: str) -> None:
        """
        Обрабатывает событие `pioneer_accepted`.

        Создает профиль пользователя и добавляет первую запись в историю.

        Args:
            data (dict[str, Any]): Полные данные события.
            phone (str): Телефон пользователя.
        """

        profile_data = data.get('profile')
        loan_entry_data = data.get('history_entry')

        if not profile_data or not loan_entry_data:
            logger.error(f'Invalid pioneer_accepted event payload: {data}')
            return

        profile = Profile(**profile_data)
        loan_entry = LoanEntry(**loan_entry_data)

        user_data = UserDataRequest(
            phone=phone,
            profile=profile,
            loan_entry=loan_entry,
        )

        try:
            await self._data_service.create_or_update_user_data(user_data)
            logger.info(f'[PIONEER] {phone}: profile and initial loan created')
        except Exception as e:
            logger.exception(f'[PIONEER] Processing error for {phone}: {e}')
            raise

    async def _handle_repeater(self, data: dict[str, Any], phone: str) -> None:
        """
        Обрабатывает событие `repeater_accepted`.

          - Обновляет профиль пользоватля
          - Обновляет/добавляет новую запись займа.

        Args:
            data (dict[str, Any]): Данные события.
            phone (str): Телефон пользователя.
        """

        loan_entry_data = data.get('history_entry')
        if not loan_entry_data:
            logger.error(f'Invalid repeater_accepted event payload: {data}')
            return

        loan_entry = LoanEntry(**loan_entry_data)

        user_data = UserDataRequest(
            phone=phone,
            loan_entry=loan_entry,
        )

        try:
            await self._data_service.create_or_update_user_data(user_data)
            logger.info(f'[REPEATER] {phone}: loan {loan_entry.loan_id} added')
        except Exception as e:
            logger.exception(f'[REPEATER] Processing error for {phone}: {e}')
            raise
