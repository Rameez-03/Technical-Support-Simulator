"""Stage 2: Investigate — works the ticket step by step and checks the known errors DB."""

import json
from pathlib import Path

KNOWN_ERRORS_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "known_errors.json"


def _load_known_errors():
    with open(KNOWN_ERRORS_PATH) as f:
        return json.load(f)["known_errors"]


def _match_known_error(scenario, known_errors):
    """Matches on a specific affected unit ID mentioned in the ticket description —
    narrow and precise, mirroring how an analyst recognises a unit already flagged
    before. Deliberately not a generic tag/keyword overlap: those are too broad
    (e.g. "fault-code" would match almost any software ticket) and would mask the
    known-errors DB actually learning a brand new root cause."""
    description = scenario.get("description", "").lower()
    for error in known_errors:
        if any(unit.lower() in description for unit in error.get("affected_units", [])):
            return error
    return None


def investigate(scenario, ticket_state, client):
    ticket_id = ticket_state["ticket_id"]
    steps = scenario["investigation_steps"]
    findings = scenario.get("findings", [])

    print(f"[INVESTIGATE] {scenario['scenario_id']} — working ticket #{ticket_id} "
          f"({len(steps)} steps)...")

    for i, step in enumerate(steps):
        finding = findings[i] if i < len(findings) else "Completed, proceeding to next check."
        note = f"Step {i + 1}/{len(steps)}\nAction taken: {step}\nFinding: {finding}"
        client.add_note(ticket_id, note, private=True)

    known_error = None
    if scenario.get("known_error_check"):
        known_error = _match_known_error(scenario, _load_known_errors())
        if known_error:
            print(f"[INVESTIGATE] {scenario['scenario_id']} — matched known error {known_error['id']}")
            client.add_note(
                ticket_id,
                f"Known error match: {known_error['id']} — {known_error['title']}\n"
                f"Workaround on file: {known_error['workaround']}",
                private=True,
            )

    escalate = scenario.get("escalate", False)
    root_cause = scenario.get("resolution") or scenario.get("escalation_reason", "")

    return {
        "resolved": not escalate,
        "root_cause": root_cause,
        "known_error": known_error is not None,
        "known_error_id": known_error["id"] if known_error else None,
        "escalate": escalate,
    }
