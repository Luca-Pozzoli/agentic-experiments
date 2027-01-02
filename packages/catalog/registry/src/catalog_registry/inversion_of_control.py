from collections.abc import AsyncIterator

from catalog_application import BoardGamesReader, SearchBoardGamesHandler
from catalog_entrypoint.langchain.board_game.search import SearchBoardGamesTool
from catalog_entrypoint.langchain.skill import CatalogSkill
from catalog_infrastructure.elasticsearch.board_game_reader.implementation import (
    ElasticsearchBoardGameReader,
)
from dependency_injector.containers import DeclarativeContainer
from dependency_injector.providers import Callable, Dependency, Resource, Singleton
from elasticsearch import AsyncElasticsearch

from config import ElasticsearchReadStoreConfig, ReadStoreConfig, ReadStoreKind


async def _open_elasticsearch_client(
    config: ElasticsearchReadStoreConfig,
) -> AsyncIterator[AsyncElasticsearch]:
    client: AsyncElasticsearch = AsyncElasticsearch(
        hosts=[str(config.url)],
        basic_auth=(config.username, config.password.get_secret_value()),
    )
    try:
        yield client
    finally:
        await client.close()


def _build_board_games_reader(
    config: ReadStoreConfig, client: AsyncElasticsearch
) -> BoardGamesReader:
    match config.kind:
        case ReadStoreKind.Elasticsearch:
            return ElasticsearchBoardGameReader(client=client)


class CatalogInversionOfControl(DeclarativeContainer):
    read_store_config: Dependency[ReadStoreConfig] = Dependency()

    elasticsearch_client: Resource[AsyncElasticsearch] = Resource(
        _open_elasticsearch_client, config=read_store_config
    )

    search_board_games_handler: Singleton[SearchBoardGamesHandler] = Singleton(
        SearchBoardGamesHandler,
        reader=Callable(
            _build_board_games_reader,
            config=read_store_config,
            client=elasticsearch_client,
        ),
    )
    search_board_games_tool: Singleton[SearchBoardGamesTool] = Singleton(
        SearchBoardGamesTool, handler=search_board_games_handler
    )
    skill: Singleton[CatalogSkill] = Singleton(
        CatalogSkill, search_board_games=search_board_games_tool
    )
