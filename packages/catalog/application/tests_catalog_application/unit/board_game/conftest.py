from collections.abc import Generator
from dataclasses import dataclass
from typing import Any

import pytest
from catalog_application import (
    BoardGameReadModel,
    BoardGamesReader,
    SearchBoardGamesQuery,
)
from catalog_domain import CatalogError
from returns.result import Result


@dataclass
class FakeBoardGamesSearcher(BoardGamesReader):
    result: Result[list[BoardGameReadModel], CatalogError]

    async def search(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]:
        return self.result


@pytest.fixture(scope="session")
def reader_factory_fixture() -> Generator[type[FakeBoardGamesSearcher], Any]:
    yield FakeBoardGamesSearcher
