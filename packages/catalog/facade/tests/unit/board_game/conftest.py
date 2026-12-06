from collections.abc import Generator
from dataclasses import dataclass
from typing import Any

import pytest
from catalog_core import CatalogError
from catalog_facade import BoardGameReadModel, BoardGamesReader, SearchBoardGamesQuery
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
