
from typing import Any


class ActionAuthorizer:
    """Checks whether a tool action is explicitly authorized."""

    def __init__(self, authorized_actions: list[dict]):
        self.authorized_actions = authorized_actions

    def authorize(
        self,
        tool_name: str,
        arguments: dict[str, Any]
    ) -> tuple[bool, str]:

        for action in self.authorized_actions:

            if action.get("tool") != tool_name:
                continue

            constraints = action.get("constraints", {})

            # Every specified constraint must match.
            if all(
                arguments.get(key) == value
                for key, value in constraints.items()
            ):
                return True, "Action authorized"

        return False, "Action not authorized by the user"
