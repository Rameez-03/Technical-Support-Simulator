"""Stage 3b: Escalate — hands the ticket to 3rd line with a structured note."""

import config


def _build_handoff_note(scenario, ticket_state, investigation_result):
    sla_hours = ticket_state["sla_hours"]
    elapsed_hours = scenario.get("simulated_elapsed_hours", sla_hours)
    remaining = round(sla_hours - elapsed_hours, 2)

    steps_done = "\n".join(f"- {step}" for step in scenario["investigation_steps"])
    findings = scenario.get("findings", [])
    ruled_out = "\n".join(f"- {f}" for f in findings[:-1]) if len(findings) > 1 else "- See investigation steps above."

    return (
        "ESCALATION HANDOFF — 3rd Line Engineering\n\n"
        f"Summary of investigation steps taken:\n{steps_done}\n\n"
        f"What was ruled out:\n{ruled_out}\n\n"
        f"SLA status: {elapsed_hours}h elapsed of {sla_hours}h target ({remaining}h remaining)\n\n"
        f"Recommended next action: {investigation_result['root_cause']}"
    )


def escalate(scenario, ticket_state, investigation_result, client):
    ticket_id = ticket_state["ticket_id"]
    print(f"[ESCALATE] {scenario['scenario_id']} — handing off ticket #{ticket_id} to 3rd line")

    note = _build_handoff_note(scenario, ticket_state, investigation_result)
    client.add_note(ticket_id, note, private=True)

    client.reassign_ticket(ticket_id, config.GROUP_3RD_LINE)
    client.update_ticket(ticket_id, status=config.STATUS_PENDING)

    sla_hours = ticket_state["sla_hours"]
    elapsed_hours = scenario.get("simulated_elapsed_hours", sla_hours)

    return {
        "ticket_id": ticket_id,
        "scenario_id": scenario["scenario_id"],
        "customer": scenario["customer"],
        "priority": ticket_state["priority_label"],
        "sla_target_hours": sla_hours,
        "time_elapsed_hours": elapsed_hours,
        "sla_met": elapsed_hours <= sla_hours,
        "outcome": "Escalated",
        "escalated": True,
    }
