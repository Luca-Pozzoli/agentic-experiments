from collections.abc import Sequence
from typing import Protocol

from langchain_core.tools import BaseTool


class ContextSkill(Protocol):
    @property
    def id(self) -> str: ...

    @property
    def name(self) -> str: ...

    @property
    def description(self) -> str: ...

    @property
    def tags(self) -> Sequence[str]: ...

    @property
    def tools(self) -> Sequence[BaseTool]: ...
