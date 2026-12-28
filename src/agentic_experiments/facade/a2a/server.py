from collections.abc import Sequence
from typing import NoReturn

import uvicorn
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler, RequestHandler
from a2a.server.routes import (
    add_a2a_routes_to_fastapi,
    create_agent_card_routes,
    create_rest_routes,
)
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from fastapi import FastAPI
from langchain_core.tools import BaseTool
from starlette.applications import Starlette

from agentic_experiments.facade.a2a.executor import build_executor
from agentic_experiments.facade.a2a.graph import get_compiled_graph
from agentic_experiments.facade.skill import ContextSkill
from config import A2AFacadeConfig


async def expose_a2a_facade(
    a2a_config: A2AFacadeConfig, skills: Sequence[ContextSkill]
) -> NoReturn:
    agent_executor: AgentExecutor = build_executor(
        get_compiled_graph(a2a_config.llm, _collect_tools(skills))
    )
    card: AgentCard = _build_orchestrator_card(str(a2a_config.public_url), skills)
    await _serve(_build_asgi_app(agent_executor, card), a2a_config)


async def _serve(asgi_app: Starlette, a2a_config: A2AFacadeConfig) -> NoReturn:  # ty: ignore[invalid-implicit-return]
    server: uvicorn.Server = uvicorn.Server(
        uvicorn.Config(asgi_app, host=str(a2a_config.host), port=a2a_config.port)
    )
    await server.serve()


def _build_asgi_app(agent_executor: AgentExecutor, card: AgentCard) -> Starlette:
    app = FastAPI()
    add_a2a_routes_to_fastapi(
        app,
        agent_card_routes=create_agent_card_routes(card),
        rest_routes=create_rest_routes(_build_request_handler(agent_executor, card)),
    )
    return app


def _build_orchestrator_card(
    base_url: str, skills: Sequence[ContextSkill]
) -> AgentCard:
    return AgentCard(
        name="Orchestrator",
        description="Application orchestrator",
        version="0.1.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(streaming=False),
        supported_interfaces=[
            AgentInterface(
                protocol_binding="HTTP+JSON", url=base_url, protocol_version="1.0"
            )
        ],
        skills=[
            AgentSkill(
                id="chat",
                name="Chat",
                description="Answer a chat message",
                tags=["chat"],
                input_modes=["text/plain"],
                output_modes=["text/plain"],
            ),
            *(_to_agent_skill(skill) for skill in skills),
        ],
    )


def _to_agent_skill(skill: ContextSkill) -> AgentSkill:
    return AgentSkill(
        id=skill.id,
        name=skill.name,
        description=skill.description,
        tags=list(skill.tags),
        input_modes=["text/plain"],
        output_modes=["text/plain"],
    )


def _collect_tools(skills: Sequence[ContextSkill]) -> list[BaseTool]:
    return [tool for skill in skills for tool in skill.tools]


def _build_request_handler(
    agent_executor: AgentExecutor, card: AgentCard
) -> RequestHandler:
    return DefaultRequestHandler(
        agent_executor=agent_executor,
        task_store=InMemoryTaskStore(),
        agent_card=card,
    )
