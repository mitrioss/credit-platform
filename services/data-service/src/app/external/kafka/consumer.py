import asyncio
import json
import logging
from typing import Any

from aiokafka import AIOKafkaConsumer, ConsumerRecord
from aiokafka.errors import KafkaConnectionError

from app.config.config import KafkaConfig

logger = logging.getLogger(__name__)

class KafkaConsumer:
    """Kafka consumer."""

    def __init__(self, kafka_config: KafkaConfig) -> None:
        self._config = kafka_config
        self._consumer = AIOKafkaConsumer(
            self._config.topic,
            bootstrap_servers=self._config.url,
            session_timeout_ms=self._config.session_timeout_ms,
            enable_auto_commit=False,
            group_id=self._config.group_id,
        )
        self._retry_timeout = self._config.retry_timeout_ms / 1000
        self._consume_task: asyncio.Task[None] | None = None
        self._is_running = False

    async def start(self) -> None:
        """Запускает потребителя и начинает прослушивание топика."""
        try:
            await self._consumer.start()
            self._is_running = True
            self._consume_task = asyncio.create_task(self.consume())
            logger.info('---Успешное подключение к кафке---')
        except KafkaConnectionError:
            logger.error('Не удается подключиться к кафке')
            self._reconnect_task = asyncio.create_task(self._reconnect())

    async def stop(self) -> None:
        """Останавливает потребителя и отменяет задачу чтения сообщений."""
        self._is_running = False
        if self._consume_task:
            self._consume_task.cancel()
        await self._consumer.stop()

    async def is_connected(self) -> bool:
        """Проверяет доступность Kafka."""
        try:
            await self._consumer._client.fetch_all_metadata()
            return True
        except Exception:
            logger.error('Kafka is not available')
            return False

    async def _reconnect(self) -> None:
        """Пытается переподключиться к Кафке."""
        while not await self.is_connected():
            logger.warning('кафка недоступна, повторная попытка через 3 сек...')
            await asyncio.sleep(3)
            try:
                await self._consumer.start()
                logger.info('--- Успешное переподключение к кафке ---')
            except KafkaConnectionError:
                continue

    async def consume(self) -> None:
        """Цикл потребления сообщений из Kafka."""
        async for message in self._consumer:
            await self._process_message(message)

    async def _process_message(self, message: ConsumerRecord) -> None:
        """Обрабатывает одно сообщение из Kafka."""
        try:
            message_data = json.loads(message.value)
        except json.JSONDecodeError:
            logger.exception('Ошибка парсинга JSON — пропускаем сообщение')
            return

        try:
            await self.handle_message(message_data)
        except Exception as e:
            logger.exception(f'Ошибка при обработке: {e}')
            return


        await self._commit_offset()
        logger.info('Offset успешно закоммичен после успешной обработки')

    async def _commit_offset(self) -> None:
        """Фиксирует смещение после успешной обработки сообщения."""
        try:
            await self._consumer.commit()
            logger.info('Offset успешно закоммичен')
        except Exception as e:
            logger.exception(f'Ошибка при commit offset: {e}')

    async def handle_message(self, message_data: dict[str, Any]) -> None:
        """Логика обработки — переопределяется в наследниках."""
        logger.info(f'Получено сообщение: {message_data}')
