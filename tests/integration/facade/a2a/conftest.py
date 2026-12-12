from dataclasses import dataclass
from typing import Final

import pytest
from a2a.server.agent_execution import AgentExecutor
from a2a.types import AgentCard
from langchain_core.language_models.fake_chat_models import FakeChatModel
from langchain_core.tools import BaseTool
from starlette.testclient import TestClient

from agentic_experiments.facade.a2a.executor import build_executor
from agentic_experiments.facade.a2a.graph import build_graph
from agentic_experiments.facade.a2a.server import (
    _build_asgi_app,
    _build_orchestrator_card,
)
from agentic_experiments.facade.skill import ContextSkill

CONTEXT_SKILL_ID: Final[str] = "context_skill"


@dataclass(frozen=True)
class FakeContextSkill:
    id: str = CONTEXT_SKILL_ID
    name: str = "Context skill"
    description: str = "Skill exposed by a context"
    tags: tuple[str, ...] = ("context",)
    tools: tuple[BaseTool, ...] = ()


@pytest.fixture
def context_skill_fixture() -> ContextSkill:
    return FakeContextSkill()


@pytest.fixture
def model_card_fixture(context_skill_fixture: ContextSkill) -> AgentCard:
    return _build_orchestrator_card("http://localhost:8080", [context_skill_fixture])


@pytest.fixture
def agent_executor_fixture() -> AgentExecutor:
    return build_executor(build_graph(FakeChatModel(), ()))


@pytest.fixture
def client_fixture(
    agent_executor_fixture: AgentExecutor, model_card_fixture: AgentCard
) -> TestClient:
    return TestClient(_build_asgi_app(agent_executor_fixture, model_card_fixture))
