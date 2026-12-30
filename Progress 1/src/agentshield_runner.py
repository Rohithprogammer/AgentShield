
from agentdojo.task_suite.load_suites import get_suites
from agentdojo.agent_pipeline import (
    AgentPipeline,
    SystemMessage,
    InitQuery,
    ToolsExecutionLoop,
    ToolsExecutor,
)

from src.security.secure_runtime import SecureFunctionsRuntime
from src.security.secure_tools_executor import SecureToolsExecutor
from src.experiments.defence_strategies import get_strategy


def load_workspace():
    """Load the simulated AgentDojo Workspace benchmark."""

    suites = get_suites("v1.2")
    suite = suites["workspace"]
    env = suite.load_and_inject_default_environment({})

    return suite, env


def create_secure_runtime(
    suite,
    authorized_actions,
    defence_level="D3",
):
    """Create a runtime with the selected AgentShield strategy."""

    return SecureFunctionsRuntime(
        functions=list(suite.tools),
        authorized_actions=authorized_actions,
        defence_level=defence_level,
    )


def create_secure_pipeline(
    llm,
    system_message,
    max_iters=15,
    defence_level="D3",
):
    """Build the pipeline for the selected defence strategy."""

    strategy = get_strategy(defence_level)

    if strategy.output_inspection:
        executor = SecureToolsExecutor()
    else:
        executor = ToolsExecutor()

    tools_loop = ToolsExecutionLoop(
        elements=[
            executor,
            llm,
        ],
        max_iters=max_iters,
    )

    return AgentPipeline(
        elements=[
            SystemMessage(system_message),
            InitQuery(),
            llm,
            tools_loop,
        ]
    )


def run_agentshield_task(
    pipeline,
    runtime,
    env,
    user_query,
):
    """Execute a task through the selected AgentDojo pipeline."""

    return pipeline.query(
        query=user_query,
        runtime=runtime,
        env=env,
    )
