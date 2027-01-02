import json
from dataclasses import asdict, dataclass
from typing import Final, NoReturn

from catalog_application import (
    DEFAULT_SEARCH_LIMIT,
    MAXIMUM_SEARCH_LIMIT,
    MINIMUM_PLAYERS_FILTER,
    MINIMUM_SEARCH_LIMIT,
    BoardGameReadModel,
    SearchBoardGamesHandler,
    SearchBoardGamesQuery,
)
from catalog_domain import CatalogError
from langchain_core.tools import BaseTool, StructuredTool, ToolException
from pydantic import BaseModel, ConfigDict, Field
from returns.future import FutureResult
from returns.io import IOResult
from returns.unsafe import unsafe_perform_io

SEARCH_BOARD_GAMES_TOOL_NAME: Final[str] = "search_board_games"
SEARCH_BOARD_GAMES_TOOL_DESCRIPTION: Final[str] = (
    "Search the board game catalog. Every filter is optional and filters are "
    "combined. Returns a JSON list of board games, each with id, name, category, "
    "minimum_players and maximum_players."
)


class SearchBoardGamesArguments(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str | None = Field(
        default=None,
        description="Words to look for in the board game name.",
    )
    players: int | None = Field(
        default=None,
        ge=MINIMUM_PLAYERS_FILTER,
        description="Number of players the board game must support.",
    )
    category: str | None = Field(
        default=None,
        description="Exact board game category, case sensitive.",
    )
    limit: int = Field(
        default=DEFAULT_SEARCH_LIMIT,
        ge=MINIMUM_SEARCH_LIMIT,
        le=MAXIMUM_SEARCH_LIMIT,
        description="Maximum number of board games to return.",
    )


@dataclass(frozen=True)
class SearchBoardGamesTool:
    handler: SearchBoardGamesHandler

    def as_langchain_tool(self) -> BaseTool:
        return StructuredTool.from_function(
            coroutine=self.search,
            name=SEARCH_BOARD_GAMES_TOOL_NAME,
            description=SEARCH_BOARD_GAMES_TOOL_DESCRIPTION,
            args_schema=SearchBoardGamesArguments,
            handle_tool_error=True,
        )

    async def search(
        self,
        name: str | None = None,
        players: int | None = None,
        category: str | None = None,
        limit: int = DEFAULT_SEARCH_LIMIT,
    ) -> str:
        content: IOResult[str, CatalogError] = await (
            FutureResult.from_result(
                SearchBoardGamesQuery.create(
                    name=name, players=players, category=category, limit=limit
                )
            )
            .bind(lambda query: FutureResult(self.handler.handle(query)))
            .map(_to_json)
            .lash(_raise_tool_exception)
        )
        return unsafe_perform_io(content.unwrap())


def _to_json(read_models: list[BoardGameReadModel]) -> str:
    return json.dumps(
        [asdict(read_model) for read_model in read_models], ensure_ascii=False
    )


def _raise_tool_exception(error: CatalogError) -> NoReturn:
    raise ToolException(error.value)
