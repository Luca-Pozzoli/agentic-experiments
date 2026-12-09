from collections.abc import AsyncIterator, Callable, Iterator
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
) -> AsyncIterator[CatalogInversionOfControl]:
    inversion_of_control: CatalogInversionOfControl = CatalogInversionOfControl(
        read_store_config=read_store_config
    )
    try:
        yield inversion_of_control
    finally:
        await inversion_of_control.shutdown_resources()


@pytest.fixture(scope="session")
def catalog_inversion_of_control_factory_fixture() -> Iterator[
    CatalogInversionOfControlFactory
]:
    yield _register_catalog_inversion_of_control
