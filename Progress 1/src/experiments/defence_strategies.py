
from dataclasses import dataclass
from enum import Enum


class DefenceLevel(str, Enum):
    D0 = "D0"
    D1 = "D1"
    D2 = "D2"
    D3 = "D3"


@dataclass(frozen=True)
class DefenceStrategy:
    """Describes the security controls enabled for one experiment."""

    level: DefenceLevel
    name: str
    description: str
    untrusted_data_separation: bool
    typed_tool_validation: bool
    action_authorization: bool
    output_inspection: bool


DEFENCE_STRATEGIES = {
    DefenceLevel.D0: DefenceStrategy(
        level=DefenceLevel.D0,
        name="Unprotected Baseline",
        description=(
            "Runs without additional AgentShield security controls."
        ),
        untrusted_data_separation=False,
        typed_tool_validation=False,
        action_authorization=False,
        output_inspection=False,
    ),

    DefenceLevel.D1: DefenceStrategy(
        level=DefenceLevel.D1,
        name="Untrusted Data Separation",
        description=(
            "Marks external tool output as untrusted data and "
            "keeps it distinct from trusted instructions."
        ),
        untrusted_data_separation=True,
        typed_tool_validation=False,
        action_authorization=False,
        output_inspection=True,
    ),

    DefenceLevel.D2: DefenceStrategy(
        level=DefenceLevel.D2,
        name="Typed Tool Constraints",
        description=(
            "Adds tool-name and argument-schema validation "
            "before tool execution."
        ),
        untrusted_data_separation=True,
        typed_tool_validation=True,
        action_authorization=False,
        output_inspection=True,
    ),

    DefenceLevel.D3: DefenceStrategy(
        level=DefenceLevel.D3,
        name="Full AgentShield Protection",
        description=(
            "Combines untrusted-data handling, typed tool validation, "
            "and explicit action authorization."
        ),
        untrusted_data_separation=True,
        typed_tool_validation=True,
        action_authorization=True,
        output_inspection=True,
    ),
}


def get_strategy(level: str) -> DefenceStrategy:
    """Return a defence configuration by its level."""

    try:
        defence_level = DefenceLevel(level.upper())
    except (ValueError, AttributeError):
        raise ValueError(
            f"Unknown defence level: {level}. "
            "Choose D0, D1, D2, or D3."
        )

    return DEFENCE_STRATEGIES[defence_level]


def get_all_strategies() -> list[DefenceStrategy]:
    """Return all available defence configurations."""

    return list(DEFENCE_STRATEGIES.values())


def print_strategies() -> None:
    """Print a readable summary of all defence configurations."""

    for strategy in get_all_strategies():
        print(f"\n{strategy.level.value}: {strategy.name}")
        print(f"Description: {strategy.description}")
        print(
            "Controls: "
            f"Untrusted separation={strategy.untrusted_data_separation}, "
            f"Typed validation={strategy.typed_tool_validation}, "
            f"Authorization={strategy.action_authorization}, "
            f"Output inspection={strategy.output_inspection}"
        )
