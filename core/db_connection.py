from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

from core.settings import settings


class DBConnection:

    def __init__(self):

        self.__engine_data = create_async_engine(
            settings.database,
            echo=False,
            pool_size=35,
            max_overflow=55,
            pool_timeout=35,
            pool_pre_ping=True,
            future=True,
            pool_recycle=1900
        )

        # Cambiamos async_scoped_session por sessionmaker simple
        self.__async_session_maker_data = sessionmaker(
            bind=self.__engine_data,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False
        )
        self.__base_data = declarative_base()

    @property
    def base_data(self):
        return self.__base_data

    @property
    def engine_data(self):
        return self.__engine_data

    @property
    def session_marker(self):
        return self.__async_session_maker_data

    async def get_async_db_data(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.__async_session_maker_data() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

async_db_connect = DBConnection()
Base = async_db_connect.base_data
# db_data_dependency = Annotated[AsyncSession, Depends(async_db_connect.get_async_db_data)]
