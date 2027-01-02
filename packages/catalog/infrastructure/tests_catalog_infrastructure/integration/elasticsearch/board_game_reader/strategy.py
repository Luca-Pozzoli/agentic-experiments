import string
from typing import Any, Final

from catalog_infrastructure.elasticsearch.board_game_reader.shared import BoardGameField
from hypothesis import strategies
from hypothesis.strategies import DrawFn, SearchStrategy

MINIMUM_PLAYERS_VALUE: int = 1
MAXIMUM_PLAYERS_VALUE: int = 16
CATEGORIES: list[str] = ["strategy", "party", "cooperative", "family"]
REQUIRED_FIELDS: list[str] = [
    BoardGameField.NAME,
    BoardGameField.MINIMUM_PLAYERS,
    BoardGameField.MAXIMUM_PLAYERS,
    BoardGameField.CATEGORY,
]

RANDOM_PLAYER_NUMBER_STRATEGY: Final[strategies.SearchStrategy[int]] = (
    strategies.integers(
        min_value=MINIMUM_PLAYERS_VALUE, max_value=MAXIMUM_PLAYERS_VALUE
    )
)


@strategies.composite
def random_player_range(draw: DrawFn) -> tuple[int, int]:
    minimum_players: int = draw(RANDOM_PLAYER_NUMBER_STRATEGY)
    maximum_players: int = draw(
        strategies.integers(min_value=minimum_players, max_value=MAXIMUM_PLAYERS_VALUE)
    )
    return minimum_players, maximum_players


@strategies.composite
def random_board_game_document(draw: DrawFn) -> dict[str, Any]:
    minimum_players, maximum_players = draw(random_player_range())
    return {
        BoardGameField.NAME: draw(
            strategies.text(
                alphabet=string.ascii_letters + " ", min_size=1, max_size=30
            )
        ),
        BoardGameField.MINIMUM_PLAYERS: minimum_players,
        BoardGameField.MAXIMUM_PLAYERS: maximum_players,
        BoardGameField.CATEGORY: draw(strategies.sampled_from(CATEGORIES)),
    }


@strategies.composite
def random_incomplete_board_game_document(draw: DrawFn) -> dict[str, Any]:
    document: dict[str, Any] = draw(random_board_game_document())
    missing_field: str = draw(strategies.sampled_from(REQUIRED_FIELDS))
    return {key: value for key, value in document.items() if key != missing_field}


def random_board_game_document_list() -> SearchStrategy[list[Any]]:
    return strategies.lists(
        random_board_game_document(),
        unique_by=lambda doc: doc[BoardGameField.NAME],
    )
