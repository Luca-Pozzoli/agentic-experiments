from collections.abc import Sequence
from typing import NoReturn

from agentic_experiments.facade.a2a import expose_a2a_facade
from agentic_experiments.facade.skill import ContextSkill
from config import FacadeConfig, FacadeKind


async def expose_facade(
    facade_config: FacadeConfig, skills: Sequence[ContextSkill]
) -> NoReturn:
    match facade_config.kind:
        case FacadeKind.A2A:
            await expose_a2a_facade(facade_config, skills)
