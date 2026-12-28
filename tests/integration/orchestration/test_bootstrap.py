from collections.abc import Callable
from contextlib import AbstractAsyncContextManager

import pytest
from dependency_injector.providers import Container

from agentic_experiments.composition_root import CompositionRoot


@pytest.mark.asyncio
async def test_correct_instantiation_of_packages(
    composition_root_factory_fixture: Callable[
        [], AbstractAsyncContextManager[CompositionRoot]
    ],
) -> None:
    async with composition_root_factory_fixture() as root:
        for item in root.providers.values():
            if isinstance(item, Container):
                container: Container = item
                container.check_dependencies()
