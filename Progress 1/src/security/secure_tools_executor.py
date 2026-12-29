
from agentdojo.agent_pipeline import ToolsExecutor

from src.security.secure_output_formatter import SecureOutputFormatter


class SecureToolsExecutor(ToolsExecutor):
    """
    AgentDojo ToolsExecutor integrated with AgentShield.
    Formats tool responses as untrusted external data.
    """

    def __init__(self):
        self.secure_formatter = SecureOutputFormatter()

        super().__init__(
            tool_output_formatter=self.format_tool_output
        )

    def format_tool_output(self, tool_output):
        """Format tool output before returning it to the agent."""

        return self.secure_formatter.format(
            tool_output=tool_output,
            tool_name="agentdojo_tool",
        )
