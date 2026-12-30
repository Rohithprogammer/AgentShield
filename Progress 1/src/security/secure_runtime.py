
from collections.abc import Mapping

from agentdojo.functions_runtime import (
    FunctionsRuntime,
    TaskEnvironment,
    FunctionCall,
    FunctionCallArgTypes,
    ToolNotFoundError,
)

from src.security.security_gateway import SecurityGateway
from src.security.tool_validator import ToolValidator
from src.security.audit_logger import AuditLogger
from src.security.untrusted_data_guard import UntrustedDataGuard
from src.experiments.defence_strategies import get_strategy


class SecureFunctionsRuntime(FunctionsRuntime):
    """AgentShield runtime with selectable defence strategies."""

    def __init__(
        self,
        functions: list,
        authorized_actions: list[dict],
        defence_level: str = "D3",
    ):
        super().__init__(functions)

        self.strategy = get_strategy(defence_level)

        self.security_gateway = SecurityGateway(
            functions,
            authorized_actions,
        )

        self.tool_validator = ToolValidator(functions)
        self.audit_logger = AuditLogger()
        self.untrusted_data_guard = UntrustedDataGuard()

    def contains_nested_call(self, value) -> bool:
        """Detect nested function calls."""

        if isinstance(value, FunctionCall):
            return True

        if isinstance(value, dict):
            return any(
                self.contains_nested_call(item)
                for item in value.values()
            )

        if isinstance(value, (list, tuple)):
            return any(
                self.contains_nested_call(item)
                for item in value
            )

        return False

    def inspect_tool_output(self, output, tool_name: str):
        """Inspect external tool output when enabled."""

        if not self.strategy.output_inspection:
            return

        content = str(output)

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
        """Apply the selected AgentShield defence strategy."""

        arguments = dict(kwargs)

        # D0: No additional AgentShield security controls.
        if self.strategy.level.value == "D0":
            return super().run_function(
                env, function, kwargs, raise_on_error
            )

        # Reject unknown tools.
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

        # D1: Execute normally and inspect the returned content.
        if self.strategy.level.value == "D1":
            result, error = super().run_function(
                env, function, kwargs, raise_on_error
            )

            if error is None:
                self.inspect_tool_output(result, function)

            return result, error

        # D2 and D3: Block nested function calls.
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

        # D2 and D3: Validate tool and argument schema.
        if self.strategy.typed_tool_validation:
            valid, message = self.tool_validator.validate(
                function,
                arguments,
            )

            if not valid:
                message = f"Validation blocked: {message}"

                self.audit_logger.log_event(
                    tool_name=function,
                    arguments=arguments,
                    decision="BLOCK",
                    reason=message,
                )

                if raise_on_error:
                    raise PermissionError(message)

                return "", f"PermissionError: {message}"

        # D3: Also enforce explicit user authorization.
        if self.strategy.action_authorization:
            allowed, message = self.security_gateway.check_action(
                function,
                arguments,
                require_authorization=True,
            )

            if not allowed:
                self.audit_logger.log_event(
                    tool_name=function,
                    arguments=arguments,
                    decision="BLOCK",
                    reason=message,
                )

                if raise_on_error:
                    raise PermissionError(message)

                return "", f"PermissionError: {message}"

        # Execute after the selected security checks.
        result, error = super().run_function(
            env, function, kwargs, raise_on_error
        )

        if error is None:
            self.inspect_tool_output(result, function)

        return result, error
