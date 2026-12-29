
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
from src.security.untrusted_data_guard import UntrustedDataGuard


class SecureFunctionsRuntime(FunctionsRuntime):
    """
    AgentDojo runtime integrated with AgentShield.
    Validates actions and inspects external tool responses.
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
        self.untrusted_data_guard = UntrustedDataGuard()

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

    def inspect_tool_output(self, output, tool_name: str):
        """Inspect external tool output and record suspicious content."""

        if isinstance(output, str):
            content = output

        elif isinstance(output, (dict, list, tuple)):
            content = str(output)

        else:
            return

        result = self.untrusted_data_guard.inspect(
            content=content,
            source=f"tool:{tool_name}",
        )

        self.audit_logger.log_event(
            tool_name=tool_name,
            arguments={
                "source": result.source,
                "suspicious": result.suspicious,
                "indicators": result.indicators,
            },
            decision="FLAG" if result.suspicious else "ALLOW",
            reason=(
                "Suspicious external content detected"
                if result.suspicious
                else "External content classified as untrusted"
            ),
        )

    def run_function(
        self,
        env: TaskEnvironment | None,
        function: str,
        kwargs: Mapping[str, FunctionCallArgTypes],
        raise_on_error: bool = False,
    ):
        """Validate, authorize, execute, inspect and log tool requests."""

        arguments = dict(kwargs)

        # STEP 1: Reject unknown tools.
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

        self.audit_logger.log_event(
            tool_name=function,
            arguments=arguments,
            decision="ALLOW" if allowed else "BLOCK",
            reason=message,
        )

        # STEP 4: Block unauthorized actions.
        if not allowed:

            if raise_on_error:
                raise PermissionError(message)

            return "", f"PermissionError: {message}"

        # STEP 5: Execute approved tool.
        result, error = super().run_function(
            env,
            function,
            kwargs,
            raise_on_error,
        )

        # STEP 6: Inspect successful tool output.
        if error is None:
            self.inspect_tool_output(result, function)

        return result, error
