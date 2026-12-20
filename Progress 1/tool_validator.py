
from typing import Any
from pydantic import ValidationError


class ToolValidator:
    """Validates tool names and arguments before execution."""

    def __init__(self, tools: list):
        self.tools = {tool.name: tool for tool in tools}

    def validate(
        self,
        tool_name: str,
        arguments: dict[str, Any]
    ) -> tuple[bool, str]:

        # 1. Check whether the tool is registered
        if tool_name not in self.tools:
            return False, f"Tool not allowed: {tool_name}"

        # 2. Check argument structure
        if not isinstance(arguments, dict):
            return False, "Arguments must be a dictionary"

        # 3. Validate against the real AgentDojo schema
        tool = self.tools[tool_name]

        try:
            tool.parameters.model_validate(arguments)
        except ValidationError as error:
            return False, f"Invalid arguments: {error}"

        return True, "Tool validation passed"
