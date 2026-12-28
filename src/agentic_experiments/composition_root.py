from catalog_registry import CatalogInversionOfControl
from dependency_injector.containers import DeclarativeContainer
from dependency_injector.providers import Container, Dependency, Singleton

from agentic_experiments.facade.skill import ContextSkill
from config import ConfigContext, ConfigurationInversionOfControl


def _collect_context_skills(*skills: ContextSkill) -> tuple[ContextSkill, ...]:
    return skills


class CompositionRoot(DeclarativeContainer):
    config_context: Dependency[ConfigContext] = Dependency()

    config_container: Container[ConfigurationInversionOfControl] = Container(
        container_cls=ConfigurationInversionOfControl,
        config_context=config_context,
    )

    catalog: Container[CatalogInversionOfControl] = Container(
        container_cls=CatalogInversionOfControl,
        read_store_config=config_container.app_config.provided.persistence.read_store,
    )

    context_skills: Singleton[tuple[ContextSkill, ...]] = Singleton(
        _collect_context_skills, catalog.skill
    )
