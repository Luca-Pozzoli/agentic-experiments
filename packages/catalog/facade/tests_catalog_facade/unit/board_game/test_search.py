import pytest
from catalog_core import CatalogError
from catalog_facade import (
    BoardGameReadModel,
    SearchBoardGamesHandler,
    SearchBoardGamesQuery,
)
from hypothesis import given, strategies
from returns.result import Failure, Result, Success

from tests_catalog_facade.unit.board_game.conftest import FakeBoardGamesSearcher
from tests_catalog_facade.unit.board_game.strategy import (
    async_pbt_settings,
    random_board_game_read_models,
    random_non_positive_players,
    random_optional_players,
    random_optional_text,
    random_out_of_range_limit,
    random_search_query,
    random_valid_limit,
)


@given(
    name=random_optional_text(),
    players=random_optional_players(),
    category=random_optional_text(),
    limit=random_valid_limit(),
)
def test_given_valid_values_when_creating_search_query_then_expect_query_with_same_values(
    name: str | None,
    players: int | None,
    category: str | None,
    limit: int,
) -> None:
    result: Result[SearchBoardGamesQuery, CatalogError] = SearchBoardGamesQuery.create(
        name=name, players=players, category=category, limit=limit
    )

    assert result == Success(
        SearchBoardGamesQuery(
            name=name, players=players, category=category, limit=limit
        )
    )


@given(limit=random_out_of_range_limit())
def test_given_out_of_range_limit_when_creating_search_query_then_expect_invalid_search_limit(
    limit: int,
) -> None:
    result: Result[SearchBoardGamesQuery, CatalogError] = SearchBoardGamesQuery.create(
        limit=limit
    )

    assert result == Failure(CatalogError.INVALID_SEARCH_LIMIT)


@given(players=random_non_positive_players())
def test_given_non_positive_players_when_creating_search_query_then_expect_invalid_players_count(
    players: int,
) -> None:
    result: Result[SearchBoardGamesQuery, CatalogError] = SearchBoardGamesQuery.create(
        players=players
    )

    assert result == Failure(CatalogError.INVALID_PLAYERS_COUNT)


@pytest.mark.asyncio
@async_pbt_settings
@given(query=random_search_query(), read_models=random_board_game_read_models())
async def test_given_successful_reader_when_handling_search_query_then_expect_reader_read_models(
    reader_factory_fixture: type[FakeBoardGamesSearcher],
    query: SearchBoardGamesQuery,
    read_models: list[BoardGameReadModel],
) -> None:
    handler: SearchBoardGamesHandler = SearchBoardGamesHandler(
        reader_factory_fixture(Success(read_models))
    )

    result: Result[list[BoardGameReadModel], CatalogError] = await handler.handle(query)

    assert result == Success(read_models)


@pytest.mark.asyncio
@async_pbt_settings
@given(query=random_search_query(), error=strategies.sampled_from(CatalogError))
async def test_given_failing_reader_when_handling_search_query_then_expect_reader_error(
    reader_factory_fixture: type[FakeBoardGamesSearcher],
    query: SearchBoardGamesQuery,
    error: CatalogError,
) -> None:
    handler: SearchBoardGamesHandler = SearchBoardGamesHandler(
        reader_factory_fixture(Failure(error))
    )

    result: Result[list[BoardGameReadModel], CatalogError] = await handler.handle(query)

    assert result == Failure(error)
