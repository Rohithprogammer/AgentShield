# AgentShield --- Progress 1 Summary

**Project:** AgentShield --- Prompt Injection Defence Benchmark\
**Progress Period:** 20 December 2026\
**Development Phase:** Initial Security Framework Implementation\
**Status:** Initial prototype and automated tests completed

------------------------------------------------------------------------

## 1. Overview

The first development phase focused on establishing the AgentShield
development environment, exploring the AgentDojo benchmark framework,
and implementing the initial security architecture.

AgentShield aims to evaluate how tool-using AI agents respond to prompt
injection attacks embedded in external content, such as emails,
documents, and tool responses.

The initial implementation focuses on validating tool requests, checking
user authorization, blocking unauthorized actions, and recording
security decisions.

## 2. Development Environment Setup

-   Python 3.12.10
-   Virtual environment using `.venv`
-   AgentDojo 0.1.35
-   Streamlit, Pandas, NumPy, Pydantic, python-dotenv, Pytest, and
    Matplotlib
-   Visual Studio Code and Windows PowerShell

## 3. AgentDojo Exploration

The AgentDojo Workspace benchmark suite was installed and explored.

  Component                 Available
  ----------------------- -----------
  Legitimate user tasks            40
  Injection tasks                  14
  Tools                            24

The Workspace suite includes simulated email, calendar, and cloud-drive
components. The exploration helped identify available tools, their
argument schemas, and actions that require authorization.

## 4. Security Architecture Implementation

The initial D2 security prototype was implemented using five Python
modules.

### 4.1 Tool Validator

**File:** `src/security/tool_validator.py`

-   Checks whether a requested tool is registered.
-   Validates tool arguments using AgentDojo Pydantic schemas.
-   Rejects unknown tools and invalid arguments.

### 4.2 Action Authorizer

**File:** `src/security/action_authorizer.py`

-   Checks whether a requested action is explicitly authorized.
-   Compares tool names and specified argument constraints.
-   Rejects actions that do not match the authorization rules.

### 4.3 Security Gateway

**File:** `src/security/security_gateway.py`

-   Connects tool validation and action authorization.
-   Performs security checks before execution.
-   Allows or blocks requested actions based on the results.

### 4.4 Secure Runtime

**File:** `src/security/secure_runtime.py`

-   Extends AgentDojo's `FunctionsRuntime`.
-   Routes tool requests through the AgentShield Security Gateway.
-   Blocks unknown tools, invalid arguments, and unauthorized requests.
-   Temporarily blocks nested function calls.
-   Records security decisions.
-   Executes approved tool calls through the original AgentDojo runtime.

### 4.5 Audit Logger

**File:** `src/security/audit_logger.py`

-   Records security decisions in JSON Lines format.
-   Captures timestamps, tool names, arguments, decisions, and reasons.
-   Records both allowed and blocked requests.

Audit records are written to `reports/security_audit.jsonl`.

## 5. Automated Testing

Two test files were created:

-   `tests/test_secure_runtime.py`
-   `tests/test_audit_logger.py`

The tests cover:

1.  Blocking unauthorized actions.
2.  Rejecting unknown tools.
3.  Blocking invalid tool arguments.
4.  Blocking nested function calls.
5.  Recording blocked actions.
6.  Recording allowed actions.

### Test Results

  Test                           Result
  ------------------------------ --------
  Unauthorized action blocked    PASSED
  Unknown tool rejected          PASSED
  Invalid arguments blocked      PASSED
  Nested function call blocked   PASSED
  Blocked action audit logging   PASSED
  Allowed action audit logging   PASSED

**Total tests:** 6\
**Passed:** 6\
**Failed:** 0

All six automated tests passed using:

``` powershell
python -m pytest tests/ -v
```

## 6. Current Implementation Status

The initial security prototype demonstrates:

-   Tool registration checks.
-   Argument schema validation.
-   Explicit action authorization.
-   Security gateway integration.
-   Blocking unauthorized tool requests.
-   JSONL audit logging.
-   Initial automated security tests.

This is an initial D2 security prototype. It is not yet a complete
prompt injection defence benchmark or a fully integrated LLM-agent
system.

## 7. Limitations and Pending Work

-   Integration with an actual LLM-based agent.
-   Integration of the secure runtime into the complete AgentDojo
    benchmark execution flow.
-   D1: Untrusted-data separation.
-   D3: Action validation.
-   Two-phase authorization for nested function calls.
-   Execution-error logging and audit-data redaction.
-   Benchmark dataset preparation with at least 40 legitimate and 40
    adversarial scenarios.
-   Experiment management system.
-   Baseline and defence comparison experiments.
-   Attack replay viewer.
-   Streamlit evaluation dashboard.
-   Final experimental analysis and report.

## 8. Next Development Milestone

The next phase will focus on integrating the AgentShield security
runtime with an actual AgentDojo agent execution flow.

A tool-calling LLM will then be connected to the simulated environment
so that legitimate tasks and prompt injection scenarios can be tested
under controlled conditions.

The implementation will subsequently be extended with D1 and D3 defences
and evaluated against the unprotected baseline.

## 9. Conclusion

Progress 1 established the initial development environment and
implemented the first version of the AgentShield security framework.

The Tool Validator, Action Authorizer, Security Gateway, Secure Runtime,
and Audit Logger were developed and tested successfully.

All six automated tests passed, providing an initial foundation for the
next phase of LLM integration, defence development, and benchmark
evaluation.
