from dotenv import load_dotenv
from os import getenv
from threading import Lock

load_dotenv()


class Settings:
    __slots__ = [
        '__database_url',
        '__celery_broker',
        '__celery_result',
        '__log_level'
    ]
    __instance = None
    __lock = Lock()

    def __new__(cls):
        with cls.__lock:
            if cls.__instance is None:
                cls.__instance = super().__new__(cls)
        return cls.__instance

    def __init__(self):
        self.__database_url = getenv('DATABASE_URL')
        self.__celery_broker = getenv('CELERY_BROKER_URL')
        self.__celery_result = getenv('CELERY_RESULT_BACKEND')
        self.__log_level = 'INFO'


    @property
    def database(self) -> str:
        return self.__database_url

    @property
    def celery_broker(self) -> str:
        return self.__celery_broker

    @property
    def celery_result(self) -> str:
        return self.__celery_result

    @property
    def log_level(self) -> str:
        return self.__log_level


settings = Settings()