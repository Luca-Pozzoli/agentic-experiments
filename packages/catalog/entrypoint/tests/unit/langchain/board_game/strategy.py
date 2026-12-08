import string
from typing import Any, Final

from catalog_facade import MAXIMUM_SEARCH_LIMIT, BoardGameReadModel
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


@strategies.composite
def random_valid_arguments(draw: DrawFn) -> dict[str, Any]:
    return {
        "name": draw(strategies.none() | TEXT_STRATEGY),
        "players": draw(strategies.none() | PLAYERS_STRATEGY),
        "category": draw(strategies.none() | TEXT_STRATEGY),
        "limit": draw(strategies.integers(min_value=1, max_value=MAXIMUM_SEARCH_LIMIT)),
    }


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


@strategies.composite
def random_board_game_read_models(draw: DrawFn) -> list[BoardGameReadModel]:
    return draw(
        strategies.lists(random_board_game_read_model(), max_size=MAXIMUM_READ_MODELS)
    )
