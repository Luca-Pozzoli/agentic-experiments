from enum import StrEnum, auto, unique


@unique
class CatalogError(StrEnum):
    DATABASE_UNREACHABLE = auto()
    INVALID_DB_REQUEST = auto()
    INVALID_DB_CREDENTIALS = auto()
    RECORD_MAPPING_FAILED = auto()
    UNKNOWN_DATABASE_ERROR = auto()
    UNKNOWN_ERROR = auto()
