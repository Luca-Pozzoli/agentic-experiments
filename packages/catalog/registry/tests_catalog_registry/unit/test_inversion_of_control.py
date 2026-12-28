from collections.abc import Callable
from contextlib import AbstractAsyncContextManager

import pytest
from catalog_entrypoint.langchain.skill import CatalogSkill
from catalog_registry import CatalogInversionOfControl
from hypothesis import given

from config import ElasticsearchReadStoreConfig, ReadStoreConfig
from tests_catalog_registry.unit.strategy import (
    async_pbt_settings,
    random_elasticsearch_read_store_config,
)


@pytest.mark.asyncio
@async_pbt_settings
@given(read_store_config=random_elasticsearch_read_store_config())
async def test_given_elasticsearch_read_store_when_resolving_skill_then_expect_catalog_skill(
    catalog_inversion_of_control_factory_fixture: Callable[
        [ReadStoreConfig], AbstractAsyncContextManager[CatalogInversionOfControl]
    ],
    read_store_config: ElasticsearchReadStoreConfig,
) -> None:
    async with catalog_inversion_of_control_factory_fixture(
        read_store_config
    ) as inversion_of_control:
        skill: CatalogSkill = await inversion_of_control.skill.async_()

    assert isinstance(skill, CatalogSkill)
