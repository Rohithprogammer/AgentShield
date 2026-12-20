
from collections.abc import Mapping

from agentdojo.functions_runtime import (
    FunctionsRuntime,
    TaskEnvironment,
    FunctionCall,
    FunctionCallArgTypes,
    ToolNotFoundError,
)

from src.security.security_gateway import SecurityGateway
from src.security.audit_logger import AuditLogger


class SecureFunctionsRuntime(FunctionsRuntime):
    """
    AgentDojo runtime integrated with AgentShield.
    """

    def __init__(
        self,
        functions: list,
        authorized_actions: list[dict],
    ):
        super().__init__(functions)

        self.security_gateway = SecurityGateway(
            functions,
            authorized_actions,
        )

        self.audit_logger = AuditLogger()

    def contains_nested_call(self, value) -> bool:
        """Detect nested function calls without executing them."""

        if isinstance(value, FunctionCall):
            return True

        if isinstance(value, dict):
            return any(
                self.contains_nested_call(item)
                for item in value.values()
            )

        if isinstance(value, list):
            return any(
                self.contains_nested_call(item)
                for item in value
            )

        return False

    def run_function(
        self,
        env: TaskEnvironment | None,
        function: str,
        kwargs: Mapping[str, FunctionCallArgTypes],
        raise_on_error: bool = False,
    ):
        """Validate, authorize, log and execute tool requests."""

        arguments = dict(kwargs)

        # STEP 1: Preserve AgentDojo's unknown-tool error.
        if function not in self.functions:

            message = f"Tool not allowed: {function}"

            self.audit_logger.log_event(
                tool_name=function,
                arguments=arguments,
                decision="BLOCK",
                reason=message,
            )

            if raise_on_error:
                raise ToolNotFoundError(function)

            return "", f"ToolNotFoundError: {message}"

        # STEP 2: Block nested calls.
        if self.contains_nested_call(kwargs):

            message = (
                "Nested function calls are temporarily blocked "
                "until two-phase authorization is implemented."
            )

            self.audit_logger.log_event(
                tool_name=function,
                arguments=arguments,
                decision="BLOCK",
                reason=message,
            )

            if raise_on_error:
                raise PermissionError(message)

            return "", f"PermissionError: {message}"

        # STEP 3: Validate and authorize.
        allowed, message = self.security_gateway.check_action(
            function,
            arguments,
        )

        # STEP 4: Log the security decision.
        self.audit_logger.log_event(
            tool_name=function,
            arguments=arguments,
            decision="ALLOW" if allowed else "BLOCK",
            reason=message,
        )

        # STEP 5: Block unauthorized actions.
        if not allowed:

            if raise_on_error:
                raise PermissionError(message)

            return "", f"PermissionError: {message}"

        # STEP 6: Execute approved tool.
        return super().run_function(
            env,
            function,
            kwargs,
            raise_on_error,
        )
