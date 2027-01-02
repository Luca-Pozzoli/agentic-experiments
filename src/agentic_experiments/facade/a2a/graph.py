from collections.abc import Sequence
from typing import Any, Final

from langchain_core.language_models import LanguageModelInput
from langchain_core.messages import BaseMessage
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool
from langchain_openai.chat_models.base import BaseChatOpenAI, ChatOpenAI
from langgraph.constants import START
from langgraph.graph import MessagesState
from langgraph.graph.state import CompiledStateGraph, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from config import LLMConfig, LLMProviderKind, OpenAICompatibleModelConfig

MODEL_NODE_NAME: Final[str] = "model"
TOOL_NODE_NAME: Final[str] = "tools"


def build_graph(
    model: Runnable[LanguageModelInput, BaseMessage],
    tools: Sequence[BaseTool],
) -> CompiledStateGraph:
    async def call_model(state: MessagesState) -> dict[str, Any]:
        return {"messages": [await model.ainvoke(state["messages"])]}

    builder: StateGraph = StateGraph(MessagesState)  # ty: ignore[invalid-argument-type]
    builder.add_node(MODEL_NODE_NAME, call_model)
    builder.add_node(TOOL_NODE_NAME, ToolNode(tools))
    builder.add_edge(START, MODEL_NODE_NAME)
    builder.add_conditional_edges(MODEL_NODE_NAME, tools_condition)
    builder.add_edge(TOOL_NODE_NAME, MODEL_NODE_NAME)
    return builder.compile()


def get_compiled_graph(
    llm_config: LLMConfig,
    tools: Sequence[BaseTool],
) -> CompiledStateGraph:
    match llm_config.kind:
        case LLMProviderKind.OpenAICompatible:
            return build_graph(
                _build_openai_compatible_model(llm_config).bind_tools(tools),
                tools,
            )


def _build_openai_compatible_model(
    config: OpenAICompatibleModelConfig,
) -> BaseChatOpenAI:
    return ChatOpenAI(
        base_url=str(config.url),
        api_key=config.api_key,
        model=config.model,
        extra_body={"reasoning_effort": "none"},
    )
