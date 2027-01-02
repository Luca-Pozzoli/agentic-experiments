from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Final

import pytest
from _pytest.fixtures import SubRequest
from pytest import MonkeyPatch

from tests_shared_config.unit.creation.strategy import APP_CONFIG_KINDS, AppConfigKinds

APP_ENV_PREFIX: Final[str] = "APP_"


@pytest.fixture(
    params=APP_CONFIG_KINDS,
    ids=lambda kinds: f"{kinds.facade.name}-{kinds.read_store.name}",
)
def app_config_kinds_fixture(request: SubRequest) -> Iterator[AppConfigKinds]:
    yield request.param


@pytest.fixture
def dotenv_file_writer_fixture(
    tmp_path: Path,
) -> Iterator[Callable[[dict[str, Any]], Path]]:
    def dotenv_file_writer(content: dict[str, Any]) -> Path:
        dotenv_file_path: Path = Path(tmp_path, ".env")
        dotenv_file_path.write_text(
            _setup_dotenv_file_content(content), encoding="utf-8"
        )
        return dotenv_file_path

    yield dotenv_file_writer


@pytest.fixture
def env_vars_setup_fixture(
    monkeypatch: MonkeyPatch,
) -> Iterator[Callable[[dict[str, Any]], None]]:
    def setup(content: dict[str, Any]) -> None:
        _inject_env_vars(content, monkeypatch)

    yield setup


def _setup_dotenv_file_content(starting_content: dict) -> str:
    flattened_dict: dict = _flatten_dictionary(dictionary=starting_content)
    return "\n".join(
        f"{APP_ENV_PREFIX}{key.upper()}={value}"
        for key, value in flattened_dict.items()
    )


def _flatten_dictionary(dictionary: dict, parent_key: str = "") -> dict:
    items: list = []
    separator: str = "__"
    for key, value in dictionary.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(_flatten_dictionary(value, new_key).items())
        else:
            items.append((new_key, value))
    return dict(items)


def _inject_env_vars(starting_content: dict, monkeypatch: MonkeyPatch) -> None:
    flattened_dict: dict = _flatten_dictionary(dictionary=starting_content)
    for key, value in flattened_dict.items():
        monkeypatch.setenv(f"{APP_ENV_PREFIX}{key.upper()}", str(value))
