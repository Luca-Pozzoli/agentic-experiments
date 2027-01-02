from collections.abc import Callable
from pathlib import Path
from typing import Any

from config.creation import ConfigFactory, DotEnvConfigContext, EnvConfigContext
from config.model import AppConfig
from hypothesis import given

from tests_shared_config.unit.creation.strategy import (
    AppConfigKinds,
    random_app_config_values_by_kinds,
)


@given(app_configs=random_app_config_values_by_kinds())
def test_given_correct_dotenv_file_when_loading_config_then_expect_correct_settings(
    app_config_kinds_fixture: AppConfigKinds,
    dotenv_file_writer_fixture: Callable[[dict[str, Any]], Path],
    app_configs: dict[AppConfigKinds, dict[str, Any]],
) -> None:
    app_config_values: dict[str, Any] = app_configs[app_config_kinds_fixture]
    dotenv_file_path: Path = dotenv_file_writer_fixture(app_config_values)

    app_config: AppConfig = ConfigFactory.build(
        context=DotEnvConfigContext(path=dotenv_file_path)
    )

    _assert_config_values_are_correct(
        actual=app_config, expected=AppConfig(**app_config_values)
    )


@given(app_configs=random_app_config_values_by_kinds())
def test_given_correct_env_vars_when_loading_config_then_expect_correct_settings(
    app_config_kinds_fixture: AppConfigKinds,
    env_vars_setup_fixture: Callable[[dict[str, Any]], None],
    app_configs: dict[AppConfigKinds, dict[str, Any]],
) -> None:
    app_config_values: dict[str, Any] = app_configs[app_config_kinds_fixture]
    env_vars_setup_fixture(app_config_values)

    app_config: AppConfig = ConfigFactory.build(context=EnvConfigContext())

    _assert_config_values_are_correct(
        actual=app_config, expected=AppConfig(**app_config_values)
    )


def _assert_config_values_are_correct(
    actual: AppConfig,
    expected: AppConfig,
) -> None:
    assert actual.model_dump() == expected.model_dump()
