import string
from typing import Final

from hypothesis import HealthCheck, settings, strategies
from hypothesis.strategies import DrawFn, SearchStrategy
from pydantic import AnyHttpUrl, SecretStr

from config import ElasticsearchReadStoreConfig, ReadStoreKind

async_pbt_settings = settings(
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

SINGLE_WORD_STRATEGY: Final[SearchStrategy[str]] = strategies.text(
    alphabet=string.ascii_lowercase, min_size=1, max_size=12
)


@strategies.composite
def random_elasticsearch_read_store_config(
    draw: DrawFn,
) -> ElasticsearchReadStoreConfig:
    host: str = draw(SINGLE_WORD_STRATEGY)
    port: int = draw(strategies.integers(min_value=1, max_value=65535))
    return ElasticsearchReadStoreConfig(
        kind=ReadStoreKind.Elasticsearch,
        url=AnyHttpUrl(f"http://{host}:{port}"),
        username=draw(SINGLE_WORD_STRATEGY),
        password=SecretStr(
            draw(strategies.text(alphabet=strategies.characters(codec="ascii")))
        ),
    )
