from dataclasses import dataclass
from typing import Any, Self

from catalog_application import BoardGameReadModel
from catalog_domain import CatalogError
from returns.result import Failure, Result, Success

from catalog_infrastructure.elasticsearch.board_game_reader.shared import BoardGameField


@dataclass(frozen=True)
class BoardGameDocument:
    id: str
    name: str
    minimum_players: int
    maximum_players: int
    category: str

    @classmethod
    def from_hit(cls, hit: dict[str, Any]) -> Result[Self, CatalogError]:
        try:
            source: dict[str, Any] = hit["_source"]
            return Success(
                cls(
                    id=hit["_id"],
                    name=source[BoardGameField.NAME],
                    minimum_players=source[BoardGameField.MINIMUM_PLAYERS],
                    maximum_players=source[BoardGameField.MAXIMUM_PLAYERS],
                    category=source[BoardGameField.CATEGORY],
                )
            )
        except KeyError:
            return Failure(CatalogError.RECORD_MAPPING_FAILED)

    def to_read_model(self) -> BoardGameReadModel:
        return BoardGameReadModel(
            id=self.id,
            name=self.name,
            minimum_players=self.minimum_players,
            maximum_players=self.maximum_players,
            category=self.category,
        )
