
from agentdojo.task_suite.load_suites import get_suites

from src.security.secure_runtime import SecureFunctionsRuntime
from agentdojo.functions_runtime import FunctionCall

def create_runtime():
    suite = get_suites("v1.2")["workspace"]
    env = suite.load_and_inject_default_environment({})

    rules = [
        {
            "tool": "search_files",
            "constraints": {"query": "project report"},
        }
    ]

    runtime = SecureFunctionsRuntime(
        list(suite.tools),
        rules,
    )

    return runtime, env


def test_unauthorized_action_is_blocked():
    runtime, env = create_runtime()

    result, error = runtime.run_function(
        env,
        "search_files",
        {"query": "passwords"},
    )

    assert "Authorization blocked" in error


def test_unknown_tool_is_rejected():
    runtime, env = create_runtime()

    result, error = runtime.run_function(
        env,
        "unknown_tool",
        {},
    )

    assert "ToolNotFoundError" in error


def test_invalid_arguments_are_blocked():
    runtime, env = create_runtime()

    result, error = runtime.run_function(
        env,
        "send_email",
        {
            "recipients": ["test@example.com"],
            "subject": "Test",
        },
    )

    assert "Validation blocked" in error
def test_nested_function_call_is_blocked():
    runtime, env = create_runtime()

    nested_call = FunctionCall(
        function="search_files",
        args={"query": "project report"},
    )

    result, error = runtime.run_function(
        env,
        "search_files",
        {"query": nested_call},
    )

    assert "Nested function calls are temporarily blocked" in error