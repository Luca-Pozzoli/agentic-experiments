from dataclasses import dataclass
from typing import Protocol

from catalog_core import CatalogError
from returns.result import Result


@dataclass(frozen=True)
class BoardGameReadModel:
    id: str
    name: str
    category: str
    minimum_players: int
    maximum_players: int


@dataclass(frozen=True)
class SearchBoardGamesQuery:
    name: str | None = None
    players: int | None = None
    category: str | None = None
    limit: int = 10


class BoardGamesReader(Protocol):
    async def search(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]: ...
