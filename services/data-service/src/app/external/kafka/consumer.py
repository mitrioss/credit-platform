import asyncio
import json
import logging
from typing import Any

from aiokafka import AIOKafkaConsumer, ConsumerRecord
from aiokafka.errors import KafkaConnectionError

from app.config_schema import KafkaConfig

logger = logging.getLogger(__name__)


class KafkaConsumer:
    """Kafka-консьюмер."""

    def __init__(self, kafka_config: KafkaConfig) -> None:
        """
        Инициализирует Kafka-консьюмера.

        Args:
            kafka_config (KafkaConfig): Конфигурация подключения к Kafka.
        """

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
        """
        Запускает консьюмера и начинает чтение сообщений из топика.
        """

        try:
            await self._consumer.start()
            self._is_running = True
            self._consume_task = asyncio.create_task(self.consume())
            logger.info('Kafka connection established successfully')
        except KafkaConnectionError:
            logger.error('Failed to connect to Kafka')
            self._reconnect_task = asyncio.create_task(self._reconnect())

    async def stop(self) -> None:
        """
        Останавливает потребителя и завершает задачу чтения сообщений.
        """

        self._is_running = False
        if self._consume_task:
            self._consume_task.cancel()
        await self._consumer.stop()
        logger.info('Kafka consumer stopped')

    async def is_connected(self) -> bool:
        """
        Проверяет доступность Kafka.

        Returns:
            bool: True — если соединение успешно, иначе False.
        """

        try:
            await self._consumer._client.fetch_all_metadata()
            return True
        except Exception:
            logger.error('Kafka is not available')
            return False

    async def _reconnect(self) -> None:
        """
        Пытается переподключиться к Kafka, пока соединение не будет установлено.
        """

        while not await self.is_connected():
            logger.warning('Kafka unavailable, retrying in 3 seconds...')
            await asyncio.sleep(3)
            try:
                await self._consumer.start()
                logger.info('Reconnected to Kafka successfully')
            except KafkaConnectionError:
                continue

    async def consume(self) -> None:
        """
        Основной цикл чтения сообщений из Kafka.
        """

        async for message in self._consumer:
            await self._process_message(message)

    async def _process_message(self, message: ConsumerRecord) -> None:
        """
        Обрабатывает одно сообщение из Kafka.

        Args:
            message (ConsumerRecord): Сообщение Kafka.
        """

        try:
            message_data = json.loads(message.value)
        except json.JSONDecodeError:
            logger.exception('Failed to parse JSON, skipping message')
            return

        try:
            await self.handle_message(message_data)
        except Exception as e:
            logger.exception(f'Message processing error: {e}')
            return

        await self._commit_offset()
        logger.info('Offset committed after successful message processing')

    async def _commit_offset(self) -> None:
        """
        Выполняет commit offset после успешной обработки сообщения.
        """

        try:
            await self._consumer.commit()
            logger.info('Offset committed successfully')
        except Exception as e:
            logger.exception(f'Commit offset failed: {e}')

    async def handle_message(self, message_data: dict[str, Any]) -> None:
        """
        Логика обработки сообщения.

        Args:
            message_data (dict[str, Any]): Данные сообщения.
        """

        logger.info(f'Received message: {message_data}')
