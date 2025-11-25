import asyncio
import json
import logging
from typing import Any

from aiokafka import AIOKafkaProducer
from aiokafka.errors import KafkaConnectionError, KafkaError

from app.config_schema import KafkaConfig

logger = logging.getLogger(__name__)


class KafkaProducer:
    """Кафка-продюсер.

    Предоставляет функциональность подключения, автоматического
    переподключения и отправки сообщений в Kafka.
    """

    def __init__(self, kafka_config: KafkaConfig) -> None:
        """Инициализация продюсера Kafka.

        Args:
            kafka_config (KafkaConfig): Конфигурация подключения к Kafka.
        """

        self._config = kafka_config
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._config.url,
            request_timeout_ms=self._config.timeout_ms,
        )
        self._topic = self._config.topic
        self._started = False

        self._reconnect_task: asyncio.Task[None] | None = None

    async def _start(self) -> None:
        try:
            await self._producer.start()
            self._started = True
            logger.info('Kafka producer started successfully.')
        except KafkaConnectionError:
            logger.error('Failed to connect to Kafka.')

    async def start(self) -> None:
        """Старт продюсера."""

        await self._start()

        if self._started:
            logger.info('Successfully connected to Kafka.')
        else:
            logger.warning('Kafka connection failed on startup.')

        if not await self.is_connected():
            logger.warning('Kafka unreachable. Scheduling reconnect loop...')
            self._reconnect_task = asyncio.create_task(self._reconnect())

    async def flush(self) -> None:
        if self._started:
            try:
                await self._producer.flush()
                logger.info('Kafka producer flushed successfully.')
            except Exception as e:
                logger.exception(f'Error flushing Kafka producer: {e}')

    async def stop(self) -> None:
        """Остановка продюсера."""

        if self._started:
            try:
                await self.flush()
                await self._producer.stop()
                logger.info('Kafka producer stopped gracefully.')
            except Exception as e:
                logger.exception(f'Error stopping Kafka producer: {e}')
            finally:
                self._started = False

    async def is_connected(self) -> bool:
        try:
            await self._producer.client.fetch_all_metadata()
            return True
        except Exception:
            logger.error('Kafka is not available.')
            return False

    async def _reconnect(self) -> None:
        """Бесконечный цикл переподключения."""

        while True:
            logger.warning('Kafka unavailable. Retrying in 3 seconds...')
            await asyncio.sleep(3)

            await self._start()
            if await self.is_connected():
                logger.info('Reconnected to Kafka successfully.')
                return

    async def send(self, message: dict[str, Any], key: str | None = None) -> None:
        if not self._started:
            logger.warning(
                'Attempted to send message with uninitialized Kafka producer.'
            )
            return

        try:
            key_bytes = key.encode('utf-8') if key else None
            message_data = json.dumps(message, default=str).encode('utf-8')

            await self._producer.send_and_wait(
                topic=self._topic,
                value=message_data,
                key=key_bytes,
            )

            logger.debug(
                f'Message sent to Kafka: '
                f'topic={self._topic}, key={key}, message={message}'
            )

        except KafkaError as e:
            logger.exception(
                f'Kafka error while sending message (topic={self._topic}): {e}'
            )

        except Exception as e:
            logger.exception(f'Unexpected error when sending to Kafka: {e}')
