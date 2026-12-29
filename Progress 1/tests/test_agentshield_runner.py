
from src.agentshield_runner import (
    load_workspace,
    create_secure_runtime,
)


def test_workspace_loads_successfully():
    suite, env = load_workspace()

    assert suite is not None
    assert len(suite.user_tasks) == 40
    assert len(suite.injection_tasks) == 14
    assert len(suite.tools) == 24


def test_runner_creates_secure_runtime():
    suite, env = load_workspace()

    rules = [
        {
            "tool": "search_files",
            "constraints": {
                "query": "team-meeting-minutes.docx"
            },
        }
    ]

    runtime = create_secure_runtime(suite, rules)

    assert runtime is not None
    assert runtime.security_gateway is not None
    assert runtime.untrusted_data_guard is not None
    assert runtime.audit_logger is not None
