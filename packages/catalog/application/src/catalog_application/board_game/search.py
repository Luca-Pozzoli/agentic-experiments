from dataclasses import dataclass
from typing import Final, Protocol, Self

from catalog_domain import CatalogError
from returns.result import Failure, Result, Success

DEFAULT_SEARCH_LIMIT: Final[int] = 10
MAXIMUM_SEARCH_LIMIT: Final[int] = 50
MINIMUM_PLAYERS_FILTER: Final[int] = 1
MINIMUM_SEARCH_LIMIT: Final[int] = 1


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
    limit: int = DEFAULT_SEARCH_LIMIT

    @classmethod
    def create(
        cls,
        *,
        name: str | None = None,
        players: int | None = None,
        category: str | None = None,
        limit: int = DEFAULT_SEARCH_LIMIT,
    ) -> Result[Self, CatalogError]:
        return Result.do(
            cls(name=name, players=valid_players, category=category, limit=valid_limit)
            for valid_limit in cls._validate_limit(limit)
            for valid_players in cls._validate_players(players)
        )

    @staticmethod
    def _validate_limit(limit: int) -> Result[int, CatalogError]:
        if MINIMUM_SEARCH_LIMIT <= limit <= MAXIMUM_SEARCH_LIMIT:
            return Success(limit)
        return Failure(CatalogError.INVALID_SEARCH_LIMIT)

    @staticmethod
    def _validate_players(players: int | None) -> Result[int | None, CatalogError]:
        if players is None or players >= MINIMUM_PLAYERS_FILTER:
            return Success(players)
        return Failure(CatalogError.INVALID_PLAYERS_COUNT)


class BoardGamesReader(Protocol):
    async def search(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]: ...


@dataclass(frozen=True)
class SearchBoardGamesHandler:
    reader: BoardGamesReader

    async def handle(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]:
        return await self.reader.search(query)
