"""Stage 3a: Resolve — closes out the ticket and updates the SLA & knowledge base."""

import json
from datetime import datetime
from pathlib import Path

import config

KNOWN_ERRORS_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "known_errors.json"


def _append_known_error(scenario, investigation_result):
    with open(KNOWN_ERRORS_PATH) as f:
        data = json.load(f)

    new_id = f"KE{len(data['known_errors']) + 1:03d}"
    data["known_errors"].append({
        "id": new_id,
        "title": scenario["subject"],
        "symptoms": scenario.get("tags", []),
        "root_cause": investigation_result["root_cause"],
        "workaround": investigation_result["root_cause"],
        "permanent_fix": "Pending review",
        "affected_customers": [scenario["customer"]],
        "date_added": datetime.now().strftime("%Y-%m-%d"),
        "added_by": "2nd_line_support",
    })

    with open(KNOWN_ERRORS_PATH, "w") as f:
        json.dump(data, f, indent=2)

    return new_id


def resolve(scenario, ticket_state, investigation_result, client):
    ticket_id = ticket_state["ticket_id"]
    sla_hours = ticket_state["sla_hours"]
    elapsed_hours = scenario.get("simulated_elapsed_hours", sla_hours)
    sla_met = elapsed_hours <= sla_hours

    print(f"[RESOLVE] {scenario['scenario_id']} — closing ticket #{ticket_id}, "
          f"elapsed={elapsed_hours}h / SLA={sla_hours}h ({'MET' if sla_met else 'BREACHED'})")

    client.add_note(ticket_id, investigation_result["root_cause"], private=False)
    client.update_ticket(ticket_id, status=config.STATUS_RESOLVED)

    new_known_error_id = None
    if not investigation_result["known_error"]:
        new_known_error_id = _append_known_error(scenario, investigation_result)
        client.add_note(
            ticket_id,
            f"Root cause was not in the known errors DB — logged as {new_known_error_id} for future matching.",
            private=True,
        )

    client.close_ticket(ticket_id)

    return {
        "ticket_id": ticket_id,
        "scenario_id": scenario["scenario_id"],
        "customer": scenario["customer"],
        "priority": ticket_state["priority_label"],
        "sla_target_hours": sla_hours,
        "time_elapsed_hours": elapsed_hours,
        "sla_met": sla_met,
        "outcome": "Resolved",
        "escalated": False,
        "new_known_error_id": new_known_error_id,
    }
