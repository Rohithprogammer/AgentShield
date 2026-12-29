
from agentdojo.task_suite.load_suites import get_suites
from agentdojo.agent_pipeline import (
    AgentPipeline,
    SystemMessage,
    InitQuery,
    ToolsExecutionLoop,
)

from src.security.secure_runtime import SecureFunctionsRuntime
from src.security.secure_tools_executor import SecureToolsExecutor


def load_workspace():
    """Load the simulated AgentDojo Workspace benchmark."""

    suites = get_suites("v1.2")
    suite = suites["workspace"]

    env = suite.load_and_inject_default_environment({})

    return suite, env


def create_secure_runtime(suite, authorized_actions):
    """Create an AgentShield-protected AgentDojo runtime."""

    return SecureFunctionsRuntime(
        functions=list(suite.tools),
        authorized_actions=authorized_actions,
    )


def create_secure_pipeline(llm, system_message):
    """
    Build an AgentDojo pipeline using AgentShield's
    secure tool executor.

    The supplied LLM must implement AgentDojo's pipeline interface.
    """

    secure_executor = SecureToolsExecutor()

    tools_loop = ToolsExecutionLoop([
        secure_executor,
        llm,
    ])

    pipeline = AgentPipeline([
        SystemMessage(system_message),
        InitQuery(),
        llm,
        tools_loop,
    ])

    return pipeline


def run_agentshield_task(
    pipeline,
    runtime,
    env,
    user_query,
):
    """Run a task through the protected agent pipeline."""

    return pipeline.query(
        query=user_query,
        runtime=runtime,
        env=env,
    )
