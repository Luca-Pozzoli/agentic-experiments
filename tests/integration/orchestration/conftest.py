from collections.abc import AsyncGenerator, Awaitable, Callable, Iterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager

import pytest
from pytest import MonkeyPatch

from agentic_experiments.composition_root import CompositionRoot
from config import EnvConfigContext, FacadeKind, LLMProviderKind, ReadStoreKind


@pytest.fixture
def env_vars_setup_fixture(monkeypatch: MonkeyPatch) -> Iterator[None]:
    _inject_env_vars(
        {
            "facade": {
                "kind": FacadeKind.A2A,
                "host": "127.0.0.1",
                "port": 8080,
                "public_url": "http://127.0.0.1:8080",
                "llm": {
                    "kind": LLMProviderKind.OpenAICompatible,
                    "api_key": "EMPTY",
                    "url": "http://127.0.0.1:11434/v1",
                    "model": "MODEL",
                },
            },
            "persistence": {
                "read_store": {
                    "kind": ReadStoreKind.Elasticsearch,
                    "url": "http://127.0.0.1:9200",
                    "username": "elastic",
                    "password": "PASSWORD",
                }
            },
        },
        monkeypatch,
    )

    yield


@asynccontextmanager
async def _activate_composition_root() -> AsyncGenerator[CompositionRoot]:
    root: CompositionRoot = CompositionRoot()
    root.config_context.override(provider=EnvConfigContext())
    initialization: Awaitable[None] | None = root.init_resources()
    if initialization is not None:
        await initialization
    root.apply_container_providers_overridings()
    try:
        yield root
    finally:
        shutdown: Awaitable[None] | None = root.shutdown_resources()
        if shutdown is not None:
            await shutdown


@pytest.fixture
def composition_root_factory_fixture(
    env_vars_setup_fixture: None,
) -> Iterator[Callable[[], AbstractAsyncContextManager[CompositionRoot]]]:
    yield _activate_composition_root


def _inject_env_vars(starting_content: dict, monkeypatch: MonkeyPatch) -> None:
    flattened_dict: dict = _flatten_dictionary(dictionary=starting_content)
    for key, value in flattened_dict.items():
        monkeypatch.setenv(f"APP_{key.upper()}", str(value))


def _flatten_dictionary(dictionary: dict, parent_key: str = "") -> dict:
    items: list = []
    separator: str = "__"
    for key, value in dictionary.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(_flatten_dictionary(value, new_key).items())
        else:
            items.append((new_key, value))
    return dict(items)
