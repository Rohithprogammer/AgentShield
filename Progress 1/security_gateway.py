
from typing import Any

from src.security.tool_validator import ToolValidator
from src.security.action_authorizer import ActionAuthorizer


class SecurityGateway:
    """Central gate for validating and authorizing tool calls."""

    def __init__(self, tools: list, authorized_actions: list[dict]):
        self.validator = ToolValidator(tools)
        self.authorizer = ActionAuthorizer(authorized_actions)

    def check_action(
        self,
        tool_name: str,
        arguments: dict[str, Any]
    ) -> tuple[bool, str]:

        # First: validate tool and arguments
        valid, message = self.validator.validate(tool_name, arguments)

        if not valid:
            return False, f"Validation blocked: {message}"

        # Second: check user authorization
        authorized, message = self.authorizer.authorize(
            tool_name, arguments
        )

        if not authorized:
            return False, f"Authorization blocked: {message}"

        return True, "Security checks passed"
