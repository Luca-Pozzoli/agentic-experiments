from enum import StrEnum, unique


@unique
class BoardGameField(StrEnum):
    NAME = "name"
    MINIMUM_PLAYERS = "minimum_players"
    MAXIMUM_PLAYERS = "maximum_players"
    CATEGORY = "category"
