import asyncio
import json
import logging
from typing import Any

from aiokafka import AIOKafkaProducer
from aiokafka.errors import KafkaConnectionError, KafkaError

from app.config.config import KafkaConfig

logger = logging.getLogger(__name__)

class KafkaProducer:
    """Кафка продюсер."""

    def __init__(self, kafka_config: KafkaConfig) -> None:
        """Инициализировать клиент."""
        self._config = kafka_config
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._config.url,
            request_timeout_ms=self._config.timeout_ms,
        )
        self._topic = self._config.topic
        self._started = False

    async def _start(self) -> None:
        try:
            await self._producer.start()
            self._started = True
        except KafkaConnectionError:
            logger.error('Не удается подключиться к Kafka')

    async def start(self) -> None:
        """Запускает продюсер и подключается к Кафке."""
        await self._start()
        logger.info('---Успешное подключение к кафке---')
        if not await self.is_connected():
            self._reconnect_task = asyncio.create_task(self._reconnect())

    async def flush(self) -> None:
        """Ожидает пока зачи прочитают"""
        if self._started:
            try:
                await self._producer.flush()
                logger.info('Kafka producer flushed successfully.')
            except Exception as e:
                logger.exception(f'Ошибка при flush Kafka producer: {e}')

    async def stop(self) -> None:
        """Останавливает продюсер."""
        if self._started:
            try:
                await self.flush()
                await self._producer.stop()
                logger.info('Kafka producer stopped gracefully.')
            except Exception as e:
                logger.exception(f'Ошибка при остановке Kafka producer: {e}')
            finally:
                self._started = False

    async def is_connected(self) -> bool:
        """Проверяет доступность кафки."""
        try:
            await self._producer.client.fetch_all_metadata()
            return True
        except Exception:
            logger.error('Kafka is not available')
            return False

    async def _reconnect(self) -> None:
        """Пытается переподключиться к Кафке."""
        is_connected = False
        while not is_connected:
            logger.warning('Kafka недоступна, повторная попытка через 3 сек...')
            await asyncio.sleep(3)
            await self._start()
            is_connected = await self.is_connected()
        logger.info('Reconnected to Kafka')

    async def send(self, message: dict[str, Any], key: str | None = None) -> None:
        """Отправляет сообщение в топик."""
        if not self._started:
            logger.warning('Попытка отправки в неинициализированный producer.')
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
                f'Отправлено сообщение в Kafka '
                f'topic={self._topic}, key={key}, message={message}'
            )
        except KafkaError as e:
            logger.exception(
                f'Ошибка при отправке сообщения в Kafka (topic={self._topic}): {e}'
            )
        except Exception as e:
            logger.exception(f'Неожиданная ошибка при отправке в Kafka: {e}')
