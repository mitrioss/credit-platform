from typing import Any

from common.schemas.loan import LoanEntry
from common.schemas.profile import Profile
from common.schemas.user_data_request import UserDataRequest
from common.system.middleware import logger

from app.config.config import KafkaConfig
from app.external.kafka.consumer import KafkaConsumer
from app.services.data_service import DataService
from app.services.exceptions import DataConflictError


class ScoringServiceConsumer(KafkaConsumer):
    def __init__(self, kafka_config: KafkaConfig, data_service: DataService) -> None:
        super().__init__(kafka_config)
        self._data_service = data_service

    async def handle_message(self, message_data: dict[str, Any]) -> None:
        version = message_data.get('version')
        if version != 1:
            logger.warning(f'Пропущено сообщение с неподдерживаемой версией: {version}')

        event_type = message_data.get('event')
        phone = message_data.get('phone')
        if not isinstance(phone, str):
            logger.error(f'Пропущено сообщение без корректного phone: {message_data}')
            return

        try:
            if event_type == 'pioneer_accepted':
                await self._handle_pioneer(message_data, phone)
            elif event_type == 'repeater_accepted':
                await self._handle_repeater(message_data, phone)
            else:
                logger.warning(f'Неизвестный event: {event_type}')
        except Exception as e:
            logger.exception(
                f'Ошибка при обработке события {event_type} ({phone}): {e}'
            )
            raise

    async def _handle_pioneer(self, data: dict[str, Any], phone: str) -> None:
        """Создаёт/обновляет профиль и добавляет первую запись истории."""
        profile_data = data.get('profile')
        loan_entry_data = data.get('history_entry')

        if not profile_data or not loan_entry_data:
            logger.error(f'Неверное событие pioneer_accepted: {data}')
            return

        profile = Profile(**profile_data)
        loan_entry = LoanEntry(**loan_entry_data)
        user_data = UserDataRequest(
            phone=phone,
            profile=profile,
            loan_entry=loan_entry
        )

        try:
            await self._data_service.create_or_update_user_data(user_data)
            logger.info(f'[PIONEER] {phone}: Создан')
        except DataConflictError:
            logger.info('f"[PIONEER] Loan {loan_entry.loan_id} уже существует')
            return
        except Exception as e:
            logger.exception(f'[PIONEER] Ошибка при обработке {phone}: {e}')
            raise

    async def _handle_repeater(self, data: dict[str, Any], phone: str) -> None:
        """Добавляет новую запись в историю"""
        loan_entry_data = data.get('history_entry')
        if not loan_entry_data:
            logger.error(f'Неверное событие repeater_accepted: {data}')
            return
        loan_entry = LoanEntry(**loan_entry_data)
        user_data = UserDataRequest(
            phone=phone,
            loan_entry=loan_entry
        )

        try:
            await self._data_service.create_or_update_user_data(user_data)
            logger.info(f'[REPEATER] {phone}: добавлен loan {loan_entry.loan_id}')
        except DataConflictError:
            logger.info('f"[REPEATER] Loan {loan_entry.loan_id} уже существует')
            return
        except Exception as e:
            logger.exception(f'[REPEATER] Ошибка при обработке {phone}: {e}')
            raise
