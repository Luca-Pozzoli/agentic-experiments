from dataclasses import dataclass
from typing import Any, Self

from catalog_application import SearchBoardGamesQuery

from catalog_infrastructure.elasticsearch.board_game_reader.shared import BoardGameField


@dataclass(frozen=True)
class BoardGameSearchRequest:
    query: dict[str, Any]
    size: int
    sort: list[dict[str, str]]

    @classmethod
    def from_query(cls, query: SearchBoardGamesQuery) -> Self:
        must: list[dict[str, Any]] = (
            [{"match": {BoardGameField.NAME: query.name}}]
            if query.name
            else [{"match_all": {}}]
        )
        filters: list[dict[str, Any]] = []
        if query.players is not None:
            filters.append(
                {"range": {BoardGameField.MINIMUM_PLAYERS: {"lte": query.players}}}
            )
            filters.append(
                {"range": {BoardGameField.MAXIMUM_PLAYERS: {"gte": query.players}}}
            )
        if query.category:
            filters.append({"term": {BoardGameField.CATEGORY: query.category}})
        return cls(
            query={"bool": {"must": must, "filter": filters}},
            sort=[{f"{BoardGameField.NAME}.keyword": "asc"}],
            size=query.limit,
        )
