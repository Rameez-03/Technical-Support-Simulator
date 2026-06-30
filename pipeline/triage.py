"""Stage 1: Triage — opens the Freshdesk ticket and starts the SLA clock."""

import config


def triage(scenario, client):
    print(f"[TRIAGE] {scenario['scenario_id']} — creating ticket for {scenario['customer']}...")

    ticket = client.create_ticket(
        subject=scenario["subject"],
        description=scenario["description"],
        email=scenario["requester_email"],
        priority=scenario["priority"],
        tags=scenario.get("tags", []),
        group_id=config.GROUP_2ND_LINE,
    )
    ticket_id = ticket["id"]

    print(f"[TRIAGE] {scenario['scenario_id']} — ticket #{ticket_id} created, "
          f"priority={scenario.get('priority_label', scenario['priority'])}, "
          f"SLA={scenario.get('sla_hours', config.DEFAULT_SLA_HOURS)}h")

    return {
        "ticket_id": ticket_id,
        "scenario_id": scenario["scenario_id"],
        "customer": scenario["customer"],
        "priority_label": scenario.get("priority_label", "Medium"),
        "sla_hours": scenario.get("sla_hours", config.DEFAULT_SLA_HOURS),
    }
