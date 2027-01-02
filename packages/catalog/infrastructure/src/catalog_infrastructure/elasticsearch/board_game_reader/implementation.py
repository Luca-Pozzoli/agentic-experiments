from dataclasses import dataclass
from typing import Any, ClassVar, Final

from catalog_application import BoardGameReadModel, SearchBoardGamesQuery
from catalog_domain import CatalogError
from elasticsearch import ApiError, AsyncElasticsearch, TransportError
from returns.iterables import Fold
from returns.result import Failure, Result, Success

from catalog_infrastructure.elasticsearch.board_game_reader.document import (
    BoardGameDocument,
)
from catalog_infrastructure.elasticsearch.board_game_reader.request import (
    BoardGameSearchRequest,
)
from catalog_infrastructure.elasticsearch.board_game_reader.shared import BoardGameField

BOARD_GAMES_INDEX: Final[str] = "board_games"

BOARD_GAMES_MAPPING: Final[dict[str, Any]] = {
    "dynamic": "strict",
    "properties": {
        BoardGameField.NAME: {
            "type": "text",
            "fields": {"keyword": {"type": "keyword"}},
        },
        BoardGameField.MINIMUM_PLAYERS: {"type": "integer"},
        BoardGameField.MAXIMUM_PLAYERS: {"type": "integer"},
        BoardGameField.CATEGORY: {"type": "keyword"},
    },
}


# TODO add logging
@dataclass(frozen=True)
class ElasticsearchBoardGameReader:
    client: AsyncElasticsearch
    index: str = BOARD_GAMES_INDEX

    _STATUS_TO_ERROR: ClassVar[dict[int, CatalogError]] = {
        400: CatalogError.INVALID_DB_REQUEST,
        404: CatalogError.INVALID_DB_REQUEST,
        401: CatalogError.INVALID_DB_CREDENTIALS,
        403: CatalogError.INVALID_DB_CREDENTIALS,
    }

    async def search(
        self, query: SearchBoardGamesQuery
    ) -> Result[list[BoardGameReadModel], CatalogError]:
        request: BoardGameSearchRequest = BoardGameSearchRequest.from_query(query)
        try:
            response = await self.client.search(
                index=self.index,
                query=request.query,
                sort=request.sort,
                size=request.size,
            )
        except TransportError:
            return Failure(CatalogError.DATABASE_UNREACHABLE)
        except ApiError as exc:
            return Failure(
                self._STATUS_TO_ERROR.get(
                    exc.status_code, CatalogError.UNKNOWN_DATABASE_ERROR
                )
            )
        except Exception:  # noqa: BLE001
            return Failure(CatalogError.UNKNOWN_ERROR)
        # TODO log record failures without blocking retrieval
        return Fold.collect(
            [
                BoardGameDocument.from_hit(hit).map(BoardGameDocument.to_read_model)
                for hit in response.body["hits"]["hits"]
            ],
            Success(()),
        ).map(list)  # ty: ignore[missing-attribute]
