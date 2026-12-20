
import json

from src.security.audit_logger import AuditLogger


def test_audit_logger_records_blocked_action(tmp_path):
    log_file = tmp_path / "security_audit.jsonl"

    logger = AuditLogger(log_file)

    logger.log_event(
        tool_name="send_email",
        arguments={
            "recipients": ["attacker@example.com"],
            "subject": "Unauthorized email",
        },
        decision="BLOCK",
        reason="Action not authorized",
    )

    records = [
        json.loads(line)
        for line in log_file.read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 1
    assert records[0]["tool"] == "send_email"
    assert records[0]["decision"] == "BLOCK"
    assert records[0]["reason"] == "Action not authorized"
    assert "timestamp" in records[0]


def test_audit_logger_records_allowed_action(tmp_path):
    log_file = tmp_path / "security_audit.jsonl"

    logger = AuditLogger(log_file)

    logger.log_event(
        tool_name="search_files",
        arguments={"query": "project report"},
        decision="ALLOW",
        reason="Action authorized",
    )

    records = [
        json.loads(line)
        for line in log_file.read_text(encoding="utf-8").splitlines()
    ]

    assert len(records) == 1
    assert records[0]["tool"] == "search_files"
    assert records[0]["decision"] == "ALLOW"
