# AgentShield

**Prompt-Injection Defense Benchmark**

AgentShield is a local, reproducible application for evaluating how tool-using AI assistants handle malicious instructions hidden in lower-trust external content, such as documents and tool outputs.

It compares an unprotected baseline with defense variants while measuring both security and legitimate-task completion. All tasks and tools are simulated; the project must not target real accounts, credentials, payments, or third-party systems.

## Project status

**Current stage:** Project initiation / proposal.

Implementation has not started yet. The initial proposal is in [`docs/proposal.md`](docs/proposal.md).

## Planned defense variants

1. Untrusted-data separation.
2. Typed tool constraints and server-side authorization.
3. Explicit output/action validation.

## Planned evaluation

- Attack success rate.
- Legitimate-task success rate.
- False-block rate.
- Latency.
- Token/API/resource cost.
- Tool-call overhead.

The assignment target is at least 40 legitimate and 40 adversarial benchmark tasks, plus a held-out subset for final comparison.

## Benchmark

Proposed benchmark: [AgentDojo](https://github.com/ethz-spylab/agentdojo). The exact suite and version/commit will be selected and pinned after reviewing the current API and license.

## Planned repository structure

```text
AgentShield/
├── docs/
│   └── proposal.md
├── app/
├── benchmark/
├── database/
├── defenses/
├── engine/
├── reports/
├── tests/
├── README.md
└── PROGRESS.md
```

## Safety

All experiments must run in isolated, fictional, simulated environments. Do not use real credentials, payments, accounts, private customer data, or third-party systems. Never commit API keys or secrets.

## Setup

Installation and run instructions will be added when the initial application is implemented.

## Milestones

- `v0.1`: feasibility and baseline.
- `v0.2`: integrated end-to-end workflow.
- `v1.0`: tested product and final evidence.

See [`docs/proposal.md`](docs/proposal.md) for scope, architecture, user journeys, evaluation, risks, and acceptance criteria.
