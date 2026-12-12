from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any
from uuid import uuid4

import pytest
from catalog_core import CatalogError
from catalog_data_access.elasticsearch.board_game_reader.implementation import (
    BOARD_GAMES_MAPPING,
    ElasticsearchBoardGameReader,
)
from catalog_data_access.elasticsearch.board_game_reader.shared import BoardGameField
from catalog_facade import BoardGameReadModel, SearchBoardGamesQuery
from elasticsearch import AsyncElasticsearch
from hypothesis import HealthCheck, given, settings
from pydantic import AnyHttpUrl

from tests_catalog_data_access.integration.elasticsearch.board_game_reader.strategy import (
    random_board_game_document_list,
    random_incomplete_board_game_document,
)


@asynccontextmanager
async def temporary_board_games_index(
    client: AsyncElasticsearch,
) -> AsyncGenerator[str]:
    index: str = f"board-games-{uuid4()}"
    await client.indices.create(index=index, mappings=BOARD_GAMES_MAPPING)
    try:
        yield index
    finally:
        await client.indices.delete(index=index)


@pytest.mark.asyncio
async def test_given_unreachable_database_when_retrieving_board_games_then_expect_database_unreachable() -> (
    None
):
    client: AsyncElasticsearch = AsyncElasticsearch(
        hosts=["http://localhost:1"], max_retries=0
    )
    try:
        reader: ElasticsearchBoardGameReader = ElasticsearchBoardGameReader(
            client=client
        )
        result = await reader.search(SearchBoardGamesQuery())
    finally:
        await client.close()

    assert result.failure() == CatalogError.DATABASE_UNREACHABLE


@pytest.mark.asyncio
async def test_given_wrong_credentials_when_retrieving_board_games_then_expect_invalid_credentials(
    elasticsearch_container_url_fixture: AnyHttpUrl,
) -> None:
    client: AsyncElasticsearch = AsyncElasticsearch(
        hosts=[str(elasticsearch_container_url_fixture)],
        basic_auth=("elastic", "wrong-password"),
    )
    try:
        reader: ElasticsearchBoardGameReader = ElasticsearchBoardGameReader(
            client=client
        )
        result = await reader.search(SearchBoardGamesQuery())
    finally:
        await client.close()

    assert result.failure() == CatalogError.INVALID_DB_CREDENTIALS


@pytest.mark.asyncio
async def test_given_search_on_missing_index_when_retrieving_board_games_then_expect_invalid_request(
    elasticsearch_client_fixture: AsyncElasticsearch,
) -> None:
    reader: ElasticsearchBoardGameReader = ElasticsearchBoardGameReader(
        client=elasticsearch_client_fixture, index="index-that-does-not-exist"
    )
    result = await reader.search(SearchBoardGamesQuery())

    assert result.failure() == CatalogError.INVALID_DB_REQUEST


@pytest.mark.asyncio
@settings(
    suppress_health_check=[HealthCheck.function_scoped_fixture],
    deadline=None,
)
@given(document=random_incomplete_board_game_document())
async def test_given_search_with_incomplete_document_then_expect_record_mapping_failed(
    elasticsearch_client_fixture: AsyncElasticsearch,
    document: dict[str, Any],
) -> None:
    async with temporary_board_games_index(elasticsearch_client_fixture) as index:
        await elasticsearch_client_fixture.index(
            index=index, document=document, refresh=True
        )
        reader: ElasticsearchBoardGameReader = ElasticsearchBoardGameReader(
            client=elasticsearch_client_fixture, index=index
        )
        result = await reader.search(SearchBoardGamesQuery())

    assert result.failure() == CatalogError.RECORD_MAPPING_FAILED


@pytest.mark.asyncio
@settings(
    suppress_health_check=[HealthCheck.function_scoped_fixture],
    deadline=None,
)
@given(documents=random_board_game_document_list())
async def test_given_valid_documents_then_expect_first_read_models_sorted_by_name(
    elasticsearch_client_fixture: AsyncElasticsearch,
    documents: list[dict[str, Any]],
) -> None:
    query: SearchBoardGamesQuery = SearchBoardGamesQuery()
    async with temporary_board_games_index(elasticsearch_client_fixture) as index:
        for position, document in enumerate(documents):
            await elasticsearch_client_fixture.index(
                index=index, id=f"game-{position}", document=document
            )
        await elasticsearch_client_fixture.indices.refresh(index=index)
        reader: ElasticsearchBoardGameReader = ElasticsearchBoardGameReader(
            client=elasticsearch_client_fixture, index=index
        )
        result = await reader.search(query)

    expected: list[BoardGameReadModel] = sorted(
        (
            BoardGameReadModel(
                id=f"game-{position}",
                name=document[BoardGameField.NAME],
                category=document[BoardGameField.CATEGORY],
                minimum_players=document[BoardGameField.MINIMUM_PLAYERS],
                maximum_players=document[BoardGameField.MAXIMUM_PLAYERS],
            )
            for position, document in enumerate(documents)
        ),
        key=lambda read_model: read_model.name,
    )[: query.limit]
    assert result.unwrap() == expected
