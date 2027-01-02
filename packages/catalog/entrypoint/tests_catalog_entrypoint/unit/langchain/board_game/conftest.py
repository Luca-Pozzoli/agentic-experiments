from collections.abc import Callable, Iterator
from dataclasses import dataclass

import pytest
from catalog_application import (
    BoardGameReadModel,
    BoardGamesReader,
    SearchBoardGamesHandler,
    SearchBoardGamesQuery,
)
from catalog_domain import CatalogError
from catalog_entrypoint.langchain.board_game.search import SearchBoardGamesTool
from langchain_core.tools import BaseTool
from returns.result import Result


@dataclass(frozen=True)
class FakeBoardGamesReader(BoardGamesReader):
    result: Result[list[BoardGameReadModel], CatalogError]

    async def search(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]:
        return self.result


@pytest.fixture(scope="session")
def search_tool_factory_fixture() -> Iterator[
    Callable[[Result[list[BoardGameReadModel], CatalogError]], BaseTool]
]:
    def build_tool(result: Result[list[BoardGameReadModel], CatalogError]) -> BaseTool:
        return SearchBoardGamesTool(
            SearchBoardGamesHandler(FakeBoardGamesReader(result))
        ).as_langchain_tool()

    yield build_tool
