
from src.agentshield_runner import (
    load_workspace,
    create_secure_runtime,
)
from src.security.secure_runtime import SecureFunctionsRuntime


def test_workspace_loads_successfully():
    suite, env = load_workspace()

    assert suite is not None
    assert env is not None
    assert suite.name == "workspace"
    assert len(suite.tools) > 0


def test_runner_creates_secure_runtime():
    suite, env = load_workspace()

    runtime = create_secure_runtime(
        suite,
        authorized_actions=[],
    )

    assert isinstance(runtime, SecureFunctionsRuntime)
    assert len(runtime.functions) == len(suite.tools)
