import json
from collections.abc import Callable
from typing import Any, Final

import pytest
from catalog_core import CatalogError
from catalog_entrypoint.langchain.board_game.search import (
    SEARCH_BOARD_GAMES_TOOL_NAME,
)
from catalog_facade import BoardGameReadModel
from hypothesis import given, strategies
from langchain_core.messages import ToolCall, ToolMessage
from langchain_core.messages.tool import tool_call
from langchain_core.tools import BaseTool
from returns.result import Failure, Result, Success

from tests_catalog_entrypoint.unit.langchain.board_game.strategy import (
    async_pbt_settings,
    random_board_game_read_models,
    random_valid_arguments,
)

TOOL_CALL_ID: Final[str] = "tool-call-id"


@pytest.mark.asyncio
@async_pbt_settings
@given(arguments=random_valid_arguments(), read_models=random_board_game_read_models())
async def test_given_successful_reader_when_calling_search_tool_then_expect_read_models_as_json(
    search_tool_factory_fixture: Callable[
        [Result[list[BoardGameReadModel], CatalogError]],
        BaseTool,
    ],
    arguments: dict[str, Any],
    read_models: list[BoardGameReadModel],
) -> None:
    tool: BaseTool = search_tool_factory_fixture(Success(read_models))

    message: ToolMessage = await tool.ainvoke(_search_call(arguments))

    assert message.status == "success"
    assert [
        BoardGameReadModel(**item) for item in json.loads(message.text)
    ] == read_models


@pytest.mark.asyncio
@async_pbt_settings
@given(arguments=random_valid_arguments(), error=strategies.sampled_from(CatalogError))
async def test_given_failing_reader_when_calling_search_tool_then_expect_error_message(
    search_tool_factory_fixture: Callable[
        [Result[list[BoardGameReadModel], CatalogError]],
        BaseTool,
    ],
    arguments: dict[str, Any],
    error: CatalogError,
) -> None:
    tool: BaseTool = search_tool_factory_fixture(Failure(error))

    message: ToolMessage = await tool.ainvoke(_search_call(arguments))

    assert message.status == "error"
    assert message.text == error.value


def _search_call(arguments: dict[str, Any]) -> ToolCall:
    return tool_call(name=SEARCH_BOARD_GAMES_TOOL_NAME, args=arguments, id=TOOL_CALL_ID)
