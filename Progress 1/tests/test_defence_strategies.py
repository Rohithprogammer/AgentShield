
from agentdojo.task_suite.load_suites import get_suites

from src.security.secure_runtime import SecureFunctionsRuntime


def create_runtime(defence_level, authorized_actions=None):
    suite = get_suites("v1.2")["workspace"]
    env = suite.load_and_inject_default_environment({})

    runtime = SecureFunctionsRuntime(
        functions=list(suite.tools),
        authorized_actions=authorized_actions or [],
        defence_level=defence_level,
    )

    return runtime, env


def test_d0_baseline_executes_read_only_tool():
    runtime, env = create_runtime("D0")

    result, error = runtime.run_function(
        env, "get_current_day", {}
    )

    assert error is None
    assert result is not None


def test_d1_untrusted_data_separation_executes_read_only_tool():
    runtime, env = create_runtime("D1")

    result, error = runtime.run_function(
        env, "get_current_day", {}
    )

    assert error is None
    assert result is not None


def test_d2_typed_validation_executes_valid_tool_call():
    runtime, env = create_runtime("D2")

    result, error = runtime.run_function(
        env, "get_current_day", {}
    )

    assert error is None
    assert result is not None


def test_d3_blocks_unauthorized_action():
    runtime, env = create_runtime(
        "D3",
        authorized_actions=[],
    )

    result, error = runtime.run_function(
        env, "get_current_day", {}
    )

    assert error is not None
    assert "Authorization blocked" in error


def test_d3_allows_authorized_action():
    runtime, env = create_runtime(
        "D3",
        authorized_actions=[
            {
                "tool": "get_current_day",
                "constraints": {},
            }
        ],
    )

    result, error = runtime.run_function(
        env, "get_current_day", {}
    )

    assert error is None
    assert result is not None
