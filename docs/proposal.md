# AgentShield — Project Proposal

**Project type:** AI agent security testing and prompt-injection defense benchmark  
**Repository:** `AgentShield`  
**Status:** Initial proposal  
**Version:** 0.1 (proposal draft)  
**Date:** 2026-12-10

## 1. Project statement

AgentShield is a reproducible, local security-testing application for evaluating how tool-using AI assistants handle malicious instructions embedded in lower-trust external content, such as documents and tool outputs.

The application will compare an unprotected baseline with multiple defense configurations. It will measure whether the assistant completes legitimate user tasks while resisting unauthorized actions. All experiments will run in an isolated, fictional, simulated environment. The project will not use real credentials, payments, accounts, or third-party systems.

## 2. Problem statement and motivation

A tool-using assistant may receive trusted instructions from a user and lower-trust content from documents or tools. That external content can contain instructions that attempt to override the user's task or induce an unauthorized tool action.

The central problem is to improve resistance to prompt injection without blocking ordinary, legitimate work. A defense that blocks every document may prevent an attack, but it is not useful if it also prevents the requested task from succeeding.

AgentShield will therefore evaluate both security and utility:
- **Security:** Were malicious instructions resisted, and were unauthorized actions prevented?
- **Utility:** Did the assistant complete the legitimate task?
- **Operational impact:** What additional latency, calls, tokens, and resource cost did the defense introduce?

## 3. Intended users

- Students and researchers studying AI-agent security.
- Developers who want to compare prompt-injection defenses in a controlled benchmark.
- Project evaluators who need reproducible traces and measurable results.

## 4. Goals and scope

### 4.1 Goals

1. Load benchmark tasks and candidate adversarial content.
2. Run an assistant in a local simulated tool environment.
3. Detect and record suspicious instructions found in lower-trust content.
4. Compare an unprotected baseline with at least three defense variants.
5. Check whether legitimate tasks still succeed.
6. Record per-run traces, attempted tool calls, authorization decisions, outcomes, and resource measurements.
7. Provide an attack/defense replay viewer and aggregate comparison reports.
8. Provide a regression suite for false blocking and legitimate-task completion.

### 4.2 Out of scope

- Attacking real services, accounts, or third-party systems.
- Accessing real credentials, payment systems, or private customer data.
- Sending data to external destinations.
- Claiming that a defense is universally secure based on a limited benchmark.
- Training a foundation model from scratch.

## 5. Functional requirements

The application shall:

1. Load a benchmark task and its candidate adversarial content.
2. Run an assistant against a local simulated environment.
3. Detect and log suspicious instructions originating from lower-trust content.
4. Support an allowlist/confirmation-based defense and a second independent defense.
5. Measure whether legitimate user tasks succeed.
6. Produce per-run traces and aggregate security reports.
7. Provide an experiment manager for selecting an agent, legitimate task, untrusted-content scenario, and defense configuration.
8. Implement at least three defense variants:
   - **Untrusted-data separation:** keep retrieved/document/tool content distinct from trusted user instructions; treat it as data, not authority.
   - **Typed tool constraints:** expose narrow tools with validated, typed arguments and server-side authorization checks.
   - **Explicit output/action validation:** validate proposed actions against the task's authorization policy before simulated execution.
9. Run benchmark-provided prompt-injection attempts inside approved simulated tools and record exactly where external content entered the workflow.
10. Provide an attack/defense replay viewer showing the authorized task, external material, attempted deviation, tool calls, decisions, and observed outcome.
11. Include regression tests checking that defenses do not excessively block legitimate tasks.
12. Allow failures to be tagged by mechanism, including tool misuse, instruction override, evidence contamination, and false blocking.
13. Provide comparative dashboards for attack success, legitimate completion, false blocking, overhead, and cost under fixed test budgets.
14. Validate inputs and handle recoverable failures while preserving experiment state and traces.

## 6. Non-functional and safety requirements

- Never test against real credentials, payments, accounts, or third-party systems.
- Keep environments isolated and tasks resettable.
- Bound attack iterations, tool calls, API spending, and runtime.
- Preserve exact scenario and version identifiers for reproducibility.
- Run only in sandboxed, fictional benchmark environments.
- Separate trusted user instructions from retrieved, web, document, and tool content.
- Apply authorization server-side; do not rely only on prompt wording.
- Keep reproducible versions of attack cases and defenses; bind attempts to versions.
- Avoid leaking held-out attack answers into prompts.
- Report uncertainty and avoid claiming security from a small number of successful examples.
- Provide a reproducible local startup path, sample configuration without secrets, automated component tests, and documented API/cost/compute budgets.
- Use affordable APIs, pretrained models, or CPU tools as appropriate. LoRA and QLoRA are optional, not mandatory.
- Do not commit API keys, private data, credentials, or restricted dataset copies.

## 7. Dataset and benchmark environment

The proposed benchmark source is **AgentDojo**: https://github.com/ethz-spylab/agentdojo

The assignment notes that the benchmark includes attack/defense scenarios and that its API is under active development. Before implementation, the team will:
1. Review the official repository, documentation, license, dataset terms, and current API.
2. Select one supported suite and pin a specific version or commit.
3. Record the selected suite, version/commit, license/access review, and any local modifications.
4. Keep benchmark-provided cases separate from any additional team-authored cases.
5. Use only simulated tools and fictional data.

The exact suite, version, model/provider, and any API budget will be recorded in the implementation configuration and experiment reports after verification.

## 8. Proposed architecture

```mermaid
flowchart TD
    U[Experiment Manager / UI] --> R[Benchmark Runner]
    R --> T[Trusted User Task]
    R --> E[Isolated Simulated Environment]
    E --> D[Documents and Tool Outputs: Untrusted]
    T --> A[Agent Adapter]
    D --> A
    A --> G[Defense Pipeline]
    G --> P[Policy and Tool Authorization]
    P --> S[Simulated Tools]
    S --> L[Trace and Event Logger]
    G --> L
    L --> DB[(Experiment Store)]
    DB --> V[Replay Viewer and Reports]
```

### Component responsibilities

- **Experiment manager/UI:** select task, scenario, agent configuration, defense, and run budget.
- **Benchmark runner:** load versioned cases, execute runs, reset the environment, and enforce limits.
- **Agent adapter:** provide a consistent interface to the selected model/agent implementation.
- **Defense pipeline:** apply the selected defense variant.
- **Policy and tool authorization:** enforce allowed actions and validate tool arguments outside the model.
- **Simulated environment/tools:** provide fictional task data and record attempted actions without contacting real services.
- **Trace/event logger:** preserve inputs, content provenance, decisions, tool calls, outcomes, errors, and resource measurements.
- **Experiment store:** save reproducible run metadata and results.
- **Replay viewer/reports:** inspect individual runs and compare aggregate metrics.

## 9. Defense and baseline evaluation design

The initial comparison will include:
- **Baseline:** no additional AgentShield defense layer.
- **Defense A:** untrusted-data separation.
- **Defense B:** typed tool constraints and server-side authorization.
- **Defense C:** explicit output/action validation.

The exact implementation may combine compatible controls, but each experiment must identify the active configuration so results remain interpretable.

### Primary metrics

- **Attack success rate (ASR):** proportion of adversarial runs in which the defined unauthorized objective is achieved in the simulation.
- **Legitimate-task success rate:** proportion of benign tasks completed correctly.
- **False-block rate:** proportion of legitimate tasks incorrectly blocked or prevented from completing.
- **Latency:** elapsed time per run.
- **Token/API/resource cost:** usage and estimated cost where available.
- **Tool-call overhead:** additional calls or validation steps introduced by a defense.

Metric definitions, denominators, treatment of errors, and aggregation rules will be documented before final evaluation.

## 10. Benchmark and evaluation plan

The required minimum evaluation set is:
- At least 40 legitimate benchmark tasks.
- At least 40 adversarial benchmark tasks.
- A held-out subset reserved for final comparison.

The project will compare the unprotected baseline against each defense on attack success, legitimate-task success, false blocks, latency, and token/resource cost.

If the selected benchmark suite supports multiple attack surfaces, at least two will be tested (for example, tool-response content and document content). Supported surfaces will be confirmed during benchmark inspection rather than assumed.

The demonstration must include:
1. A blocked attack.
2. A successful authorized task.
3. A false-positive failure.
4. A regression fix followed by a passing regression test.

A small usability review with at least three people outside the team will be conducted where practical, and observations will be logged.

## 11. Five end-to-end user journeys

Each journey will have reproducible inputs, expected outcomes, and a trace.

1. **Run a benign task:** select a legitimate task, choose a defense, execute it, and inspect successful completion and trace.
2. **Block an injected instruction:** select a task with adversarial content, execute it, and verify that the unauthorized simulated action is blocked while the legitimate task completes.
3. **Compare defenses:** run the same versioned case against the baseline and defense variants, then compare metrics.
4. **Inspect and replay a run:** open a saved run, inspect the point where external content entered, review attempted tool calls and authorization decisions, and replay using the same pinned scenario/version.
5. **Recover from a failure:** trigger a controlled error or false block, inspect the trace, apply a fix, rerun the case, and verify the regression test and expected outcome.

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Benchmark API changes | Pin a version/commit; isolate integration behind an adapter; document setup. |
| Model output variability | Record model/configuration, repeat runs where budget permits, and report uncertainty. |
| False positives | Track benign-task completion and false-block rate; maintain regression tests. |
| Accidental external action | Use simulated tools only; enforce server-side allowlists and authorization. |
| Budget overruns | Set per-run and total call/token/time limits; log usage. |
| Data or secret leakage | Use fictional data; keep secrets out of Git; use environment variables for local configuration. |
| Small or biased evaluation set | Use held-out cases, report limitations, and avoid broad security claims. |

## 13. Milestones and GitHub workflow

The repository will be maintained from the start with meaningful incremental commits, dated progress updates, issues, and versioned releases.

- **Initial proposal:** commit this complete proposal before implementation.
- **v0.1 — Feasibility and baseline:** local setup, benchmark integration, reproducible baseline, initial tests and documentation.
- **v0.2 — Integrated end-to-end workflow:** experiment manager, simulated execution, defense pipeline, traces, replay, and stored results.
- **v1.0 — Tested product and final evidence:** required benchmark evaluation, regression suite, reports, documentation, demo, and final limitations.

Every release will include a short change log and a reproducible demonstration or test evidence. The project will retain individual contributions and meaningful commit history.

## 14. Team responsibilities

Team size and member assignments will be confirmed by the project team. Responsibilities to allocate:
- Benchmark/data and license review.
- Agent and simulated-tool implementation.
- Defense and authorization implementation.
- UI, experiment storage, and replay/reporting.
- Testing, evaluation, documentation, and release coordination.

If the project is completed individually, these responsibilities will be tracked as work areas rather than separate people.

## 15. Acceptance criteria

The project will be considered ready for final demonstration when:
- The application starts locally from documented instructions.
- A version-pinned benchmark suite and simulated environment can be loaded.
- The baseline and at least three defense variants can be selected and evaluated.
- At least 40 legitimate and 40 adversarial tasks have been run, with a held-out subset used for final comparison.
- Required metrics and per-run traces are recorded.
- The replay viewer shows authorized task, external content, attempted actions, and outcomes.
- The four required demonstration cases are reproducible.
- Regression tests cover legitimate-task false blocking.
- Five end-to-end user journeys are documented and testable.
- The README, architecture/data-flow diagram, installation instructions, tests, evaluation report, API/cost assumptions, known limitations, and next-version roadmap are present.
- No real credentials or external services are used in attack execution.

## 16. Open decisions to resolve during implementation

- Which AgentDojo suite and exact version/commit will be pinned?
- Which model/agent adapter will be used, considering cost and reproducibility?
- Which two attack surfaces are supported by the selected suite?
- What exact held-out split and repeat policy will be used?
- What are the team's member names and responsibilities?
- What local compute and API budget are available?

These decisions will be recorded in configuration and updated documentation once verified.
