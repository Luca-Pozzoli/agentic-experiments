import asyncio
from collections.abc import Sequence

from agentic_experiments.composition_root import CompositionRoot
from agentic_experiments.facade import expose_facade
from agentic_experiments.facade.skill import ContextSkill
from config import ConfigContext, FacadeConfig


def start_app(config_context: ConfigContext) -> None:
    asyncio.run(_start_app(config_context))


async def _start_app(config_context: ConfigContext) -> None:
    root: CompositionRoot = await _retrieve_activated_composition_root(config_context)
    try:
        await _run(_retrieve_facade_config(root), await _retrieve_context_skills(root))
    finally:
        await _shutdown_composition_root(root)


async def _retrieve_activated_composition_root(
    config_context: ConfigContext,
) -> CompositionRoot:
    composition_root: CompositionRoot = CompositionRoot()
    composition_root.config_context.override(config_context)
    await composition_root.init_resources()
    return composition_root


def _retrieve_facade_config(root: CompositionRoot) -> FacadeConfig:
    return root.config_container().app_config().facade


async def _retrieve_context_skills(root: CompositionRoot) -> tuple[ContextSkill, ...]:
    return await root.context_skills.async_()


async def _shutdown_composition_root(root: CompositionRoot) -> None:
    await root.shutdown_resources()


async def _run(facade_config: FacadeConfig, skills: Sequence[ContextSkill]) -> None:
    await expose_facade(facade_config, skills)
