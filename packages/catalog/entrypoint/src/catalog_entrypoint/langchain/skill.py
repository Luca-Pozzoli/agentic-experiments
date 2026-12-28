from dataclasses import dataclass
from typing import Final

from langchain_core.tools import BaseTool

from catalog_entrypoint.langchain.board_game.search import SearchBoardGamesTool

CATALOG_SKILL_ID: Final[str] = "board_game_catalog"
CATALOG_SKILL_NAME: Final[str] = "Board game catalog"
CATALOG_SKILL_DESCRIPTION: Final[str] = (
    "Search board games by name, number of players and category."
)
CATALOG_SKILL_TAGS: Final[tuple[str, ...]] = ("board games", "catalog")


@dataclass(frozen=True)
class CatalogSkill:
    search_board_games: SearchBoardGamesTool

    @property
    def id(self) -> str:
        return CATALOG_SKILL_ID

    @property
    def name(self) -> str:
        return CATALOG_SKILL_NAME

    @property
    def description(self) -> str:
        return CATALOG_SKILL_DESCRIPTION

    @property
    def tags(self) -> tuple[str, ...]:
        return CATALOG_SKILL_TAGS

    @property
    def tools(self) -> tuple[BaseTool, ...]:
        return (self.search_board_games.as_langchain_tool(),)
