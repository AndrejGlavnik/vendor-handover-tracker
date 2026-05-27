from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class HandoverFinding:
    severity: str
    code: str
    workstream: str
    item: str
    message: str
    next_action: str


OPEN_STATUSES = {"not started", "in progress", "blocked", "at risk"}


def _blank(value: Any) -> bool:
    if pd.isna(value):
        return True
    return str(value).strip() == ""


def _truthy(value: Any) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def _is_open(status: Any) -> bool:
    return str(status).strip().lower() in OPEN_STATUSES


def evaluate_handover(items: pd.DataFrame, today: date) -> list[HandoverFinding]:
    findings: list[HandoverFinding] = []

    for _, row in items.iterrows():
        workstream = str(row.get("workstream", "")).strip()
        item = str(row.get("item", "")).strip()
        status = row.get("status", "")
        risk = str(row.get("risk_level", "")).strip().lower()
        due_date = pd.to_datetime(row.get("due_date"), errors="coerce")
        next_action = "" if _blank(row.get("next_action")) else str(row.get("next_action")).strip()

        if _blank(row.get("internal_owner")):
            findings.append(
                HandoverFinding(
                    severity="critical",
                    code="missing_internal_owner",
                    workstream=workstream,
                    item=item,
                    message="Internal owner is missing.",
                    next_action="Assign an internal owner before vendor exit or project closure.",
                )
            )

        if _blank(row.get("vendor_owner")) and _is_open(status):
            findings.append(
                HandoverFinding(
                    severity="high",
                    code="missing_vendor_owner",
                    workstream=workstream,
                    item=item,
                    message="Open item has no vendor owner.",
                    next_action="Confirm vendor-side owner or convert the task to an internal action.",
                )
            )

        if pd.notna(due_date) and _is_open(status):
            due = due_date.date()
            days_until_due = (due - today).days
            if days_until_due < 0:
                findings.append(
                    HandoverFinding(
                        severity="high",
                        code="overdue_open_item",
                        workstream=workstream,
                        item=item,
                        message=f"Open item is overdue by {abs(days_until_due)} day(s).",
                        next_action="Escalate the blocker or reset the due date with an accountable owner.",
                    )
                )
            elif days_until_due <= 7:
                findings.append(
                    HandoverFinding(
                        severity="medium",
                        code="due_soon",
                        workstream=workstream,
                        item=item,
                        message=f"Open item is due in {days_until_due} day(s).",
                        next_action="Confirm whether the current next action is still realistic.",
                    )
                )

        if _truthy(row.get("access_gap")) and _is_open(status):
            findings.append(
                HandoverFinding(
                    severity="high",
                    code="open_access_gap",
                    workstream=workstream,
                    item=item,
                    message="Access gap is still open.",
                    next_action="Track access owner, requested role and target system separately from general status.",
                )
            )

        if risk in {"high", "critical"} and _is_open(status):
            findings.append(
                HandoverFinding(
                    severity="high" if risk == "high" else "critical",
                    code="high_risk_open_item",
                    workstream=workstream,
                    item=item,
                    message=f"Open item is marked as {risk} risk.",
                    next_action="Review in the next governance or handover meeting.",
                )
            )

        if str(status).strip().lower() == "blocked" and _blank(row.get("dependency")):
            findings.append(
                HandoverFinding(
                    severity="high",
                    code="blocked_without_dependency",
                    workstream=workstream,
                    item=item,
                    message="Blocked item has no documented dependency.",
                    next_action="Name the dependency so the blocker can be routed to the right owner.",
                )
            )

        if _is_open(status) and not next_action:
            findings.append(
                HandoverFinding(
                    severity="medium",
                    code="missing_next_action",
                    workstream=workstream,
                    item=item,
                    message="Open item has no next action.",
                    next_action="Write a specific next action before the next status review.",
                )
            )

    return findings


def build_report(items: pd.DataFrame, findings: list[HandoverFinding], today: date) -> str:
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    ordered = sorted(findings, key=lambda finding: (severity_order.get(finding.severity, 99), finding.workstream, finding.item))

    lines = [
        "# Vendor Handover Status Report",
        "",
        f"_Generated for review date: {today.isoformat()}_",
        "",
        "## Summary",
        "",
        f"- Handover items tracked: {len(items)}",
        f"- Open items: {sum(1 for status in items['status'] if _is_open(status))}",
        f"- Findings: {len(findings)}",
        f"- Critical/high findings: {sum(1 for finding in findings if finding.severity in {'critical', 'high'})}",
        "",
        "## Status Mix",
        "",
    ]

    for status, count in items["status"].value_counts().items():
        lines.append(f"- {status}: {count}")

    if not findings:
        lines.extend(["", "No handover risks were detected against the current register."])
        return "\n".join(lines) + "\n"

    lines.extend(["", "## Findings", ""])
    for finding in ordered:
        lines.extend(
            [
                f"### {finding.severity.upper()} - {finding.code}",
                "",
                f"- Workstream: {finding.workstream}",
                f"- Item: {finding.item}",
                f"- Issue: {finding.message}",
                f"- Recommended next action: {finding.next_action}",
                "",
            ]
        )

    lines.extend(
        [
            "## Suggested Meeting Use",
            "",
            "Start with critical/high findings, confirm owners, then update the register live so the next review starts from the same source of truth.",
            "",
        ]
    )
    return "\n".join(lines)
