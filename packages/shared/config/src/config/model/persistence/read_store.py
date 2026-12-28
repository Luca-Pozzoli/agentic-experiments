from enum import StrEnum, unique
from typing import Annotated, Literal

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings

from config.model.facade.llm import NonEmptyString


@unique
class ReadStoreKind(StrEnum):
    Elasticsearch = "elasticsearch"


class ElasticsearchReadStoreConfig(BaseSettings):
    kind: Literal[ReadStoreKind.Elasticsearch]
    url: AnyHttpUrl
    username: NonEmptyString
    password: SecretStr


ReadStoreConfig = Annotated[ElasticsearchReadStoreConfig, Field(discriminator="kind")]
