from enum import StrEnum, auto, unique


@unique
class CatalogError(StrEnum):
    DATABASE_UNREACHABLE = auto()
    INVALID_DB_REQUEST = auto()
    INVALID_DB_CREDENTIALS = auto()
    INVALID_PLAYERS_COUNT = auto()
    INVALID_SEARCH_LIMIT = auto()
    RECORD_MAPPING_FAILED = auto()
    UNKNOWN_DATABASE_ERROR = auto()
    UNKNOWN_ERROR = auto()
