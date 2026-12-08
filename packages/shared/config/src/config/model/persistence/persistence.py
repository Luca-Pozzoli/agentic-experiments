from pydantic_settings import BaseSettings

from config.model.persistence.read_store import ReadStoreConfig


class PersistenceConfig(BaseSettings):
    read_store: ReadStoreConfig
