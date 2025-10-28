from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config.config import Config


def create_engine_and_session(
        config: Config
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    """Создает асинхронный движок SQLAlchemy и фабрику сессий."""
    engine: AsyncEngine = create_async_engine(config.storage.url, echo=config.app.debug)
    session_maker: async_sessionmaker[AsyncSession] = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )
    return engine, session_maker
