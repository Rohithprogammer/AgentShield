
from typing import Any

from src.security.tool_validator import ToolValidator
from src.security.action_authorizer import ActionAuthorizer


class SecurityGateway:
    """Central gate for tool validation and action authorization."""

    def __init__(self, tools: list, authorized_actions: list[dict]):
        self.validator = ToolValidator(tools)
        self.authorizer = ActionAuthorizer(authorized_actions)

    def check_action(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        require_authorization: bool = True,
    ) -> tuple[bool, str]:

        # First, validate the tool and its arguments.
        valid, message = self.validator.validate(
            tool_name,
            arguments,
        )

        if not valid:
            return False, f"Validation blocked: {message}"

        # Authorization is optional for strategy comparisons.
        if not require_authorization:
            return True, "Tool validation passed"

        authorized, message = self.authorizer.authorize(
            tool_name,
            arguments,
        )

        if not authorized:
            return False, f"Authorization blocked: {message}"

        return True, "Validation and authorization passed"
