
import json
from datetime import datetime, timezone
from pathlib import Path


class AuditLogger:
    """Records security decisions made by AgentShield."""

    def __init__(self, log_file="reports/security_audit.jsonl"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def log_event(
        self,
        tool_name: str,
        arguments: dict,
        decision: str,
        reason: str,
    ):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tool": tool_name,
            "arguments": arguments,
            "decision": decision,
            "reason": reason,
        }

        with self.log_file.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, default=str) + "\n")
