import string
from dataclasses import dataclass
from itertools import product
from typing import Any, Final, assert_never

from config.model import FacadeKind, LLMProviderKind, ReadStoreKind
from hypothesis import strategies
from hypothesis.provisional import urls
from hypothesis.strategies import DrawFn, SearchStrategy


@dataclass(frozen=True)
class AppConfigKinds:
    facade: FacadeKind
    read_store: ReadStoreKind


APP_CONFIG_KINDS: Final[list[AppConfigKinds]] = [
    AppConfigKinds(facade=facade, read_store=read_store)
    for facade, read_store in product(FacadeKind, ReadStoreKind)
]
API_KEY_STRATEGY: Final[SearchStrategy[str]] = strategies.text(
    alphabet=string.ascii_letters + string.digits + "-_",
    min_size=8,
    max_size=64,
)
MODEL_NAME_STRATEGY: Final[SearchStrategy[str]] = strategies.text(
    alphabet=string.ascii_letters + string.digits + "-_.",
    min_size=4,
    max_size=64,
)
USERNAME_STRATEGY: Final[SearchStrategy[str]] = strategies.text(
    alphabet=string.ascii_letters + string.digits + "-_",
    min_size=1,
    max_size=32,
)


def random_app_config_values_by_kinds() -> SearchStrategy[
    dict[AppConfigKinds, dict[str, Any]]
]:
    return strategies.fixed_dictionaries(
        {kinds: _random_app_config_values(kinds) for kinds in APP_CONFIG_KINDS}
    )


def _random_app_config_values(kinds: AppConfigKinds) -> SearchStrategy[dict[str, Any]]:
    return strategies.fixed_dictionaries(
        {
            "facade": _random_facade_values(kinds.facade),
            "persistence": strategies.fixed_dictionaries(
                {"read_store": _random_read_store_values(kinds.read_store)}
            ),
        }
    )


def _random_facade_values(kind: FacadeKind) -> SearchStrategy[dict[str, Any]]:
    match kind:
        case FacadeKind.A2A:
            return _random_a2a_facade_values()
        case _:
            assert_never(kind)


def _random_read_store_values(kind: ReadStoreKind) -> SearchStrategy[dict[str, Any]]:
    match kind:
        case ReadStoreKind.Elasticsearch:
            return _random_elasticsearch_read_store_values()
        case _:
            assert_never(kind)


@strategies.composite
def _random_a2a_facade_values(draw: DrawFn) -> dict[str, Any]:
    return {
        "kind": FacadeKind.A2A,
        "host": draw(strategies.ip_addresses()),
        "port": draw(strategies.integers(min_value=1, max_value=65535)),
        "public_url": draw(urls()),
        "llm": {
            "kind": LLMProviderKind.OpenAICompatible,
            "api_key": draw(API_KEY_STRATEGY),
            "url": draw(urls()),
            "model": draw(MODEL_NAME_STRATEGY),
        },
    }


@strategies.composite
def _random_elasticsearch_read_store_values(draw: DrawFn) -> dict[str, Any]:
    return {
        "kind": ReadStoreKind.Elasticsearch,
        "url": draw(urls()),
        "username": draw(USERNAME_STRATEGY),
        "password": draw(API_KEY_STRATEGY),
    }
