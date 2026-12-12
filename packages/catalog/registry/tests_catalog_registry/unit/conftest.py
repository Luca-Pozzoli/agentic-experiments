from collections.abc import AsyncGenerator, Awaitable, Callable, Iterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager

import pytest
from catalog_registry import CatalogInversionOfControl

from config import ReadStoreConfig

type CatalogInversionOfControlFactory = Callable[
    [ReadStoreConfig], AbstractAsyncContextManager[CatalogInversionOfControl]
]


@asynccontextmanager
async def _register_catalog_inversion_of_control(
    read_store_config: ReadStoreConfig,
) -> AsyncGenerator[CatalogInversionOfControl]:
    inversion_of_control: CatalogInversionOfControl = CatalogInversionOfControl(
        read_store_config=read_store_config
    )
    try:
        yield inversion_of_control
    finally:
        shutdown: Awaitable[None] | None = inversion_of_control.shutdown_resources()
        if shutdown is not None:
            await shutdown


@pytest.fixture(scope="session")
def catalog_inversion_of_control_factory_fixture() -> Iterator[
    CatalogInversionOfControlFactory
]:
    yield _register_catalog_inversion_of_control
