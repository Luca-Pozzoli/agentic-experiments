import string
from typing import Final

from catalog_facade import (
    MAXIMUM_SEARCH_LIMIT,
    BoardGameReadModel,
    SearchBoardGamesQuery,
)
from hypothesis import HealthCheck, settings, strategies
from hypothesis.strategies import DrawFn, SearchStrategy

async_pbt_settings = settings(
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

MAXIMUM_PLAYERS_VALUE: Final[int] = 16
MAXIMUM_READ_MODELS: Final[int] = 5
TEXT_STRATEGY: Final[SearchStrategy[str]] = strategies.text(
    alphabet=string.ascii_letters + " ", min_size=1, max_size=30
)
PLAYERS_STRATEGY: Final[SearchStrategy[int]] = strategies.integers(
    min_value=1, max_value=MAXIMUM_PLAYERS_VALUE
)


def random_optional_text() -> SearchStrategy[str | None]:
    return strategies.none() | TEXT_STRATEGY


def random_optional_players() -> SearchStrategy[int | None]:
    return strategies.none() | PLAYERS_STRATEGY


def random_valid_limit() -> SearchStrategy[int]:
    return strategies.integers(min_value=1, max_value=MAXIMUM_SEARCH_LIMIT)


def random_out_of_range_limit() -> SearchStrategy[int]:
    return strategies.integers(max_value=0) | strategies.integers(
        min_value=MAXIMUM_SEARCH_LIMIT + 1
    )


def random_non_positive_players() -> SearchStrategy[int]:
    return strategies.integers(max_value=0)


def random_search_query() -> SearchStrategy[SearchBoardGamesQuery]:
    return strategies.builds(
        SearchBoardGamesQuery,
        name=random_optional_text(),
        players=random_optional_players(),
        category=random_optional_text(),
        limit=random_valid_limit(),
    )


@strategies.composite
def random_board_game_read_model(draw: DrawFn) -> BoardGameReadModel:
    minimum_players: int = draw(PLAYERS_STRATEGY)
    return BoardGameReadModel(
        id=draw(TEXT_STRATEGY),
        name=draw(TEXT_STRATEGY),
        category=draw(TEXT_STRATEGY),
        minimum_players=minimum_players,
        maximum_players=draw(
            strategies.integers(
                min_value=minimum_players, max_value=MAXIMUM_PLAYERS_VALUE
            )
        ),
    )


def random_board_game_read_models() -> SearchStrategy[list[BoardGameReadModel]]:
    return strategies.lists(
        random_board_game_read_model(), max_size=MAXIMUM_READ_MODELS
    )
