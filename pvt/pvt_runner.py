"""Stage 4: PVT — Post-Release Verification Testing for a firmware release."""

import config


def run_pvt(scenario, client):
    print(f"[PVT] {scenario['scenario_id']} — running {len(scenario['test_cases'])} "
          f"test cases for {scenario['release']}...")

    results = []
    for tc in scenario["test_cases"]:
        result = tc.get("result", "FAIL")
        notes = tc.get("notes", "No notes recorded")
        print(f"[PVT]   {tc['id']} — {result} — {tc['name']}")
        results.append({"id": tc["id"], "name": tc["name"], "result": result, "notes": notes})

    failed = [r for r in results if r["result"] != "PASS"]
    sign_off = "REJECTED" if failed else "APPROVED"

    ticket = client.create_ticket(
        subject=scenario["subject"],
        description=scenario["description"],
        email=scenario["requester_email"],
        priority=4 if failed else scenario["priority"],
        tags=scenario.get("tags", []),
        ticket_type="Problem",
        group_id=config.GROUP_2ND_LINE,
    )
    ticket_id = ticket["id"]
    print(f"[PVT] {scenario['scenario_id']} — internal ticket #{ticket_id} created "
          f"({'flagged URGENT — failures found' if failed else 'sign-off: APPROVED'})")

    report_lines = [f"PVT REPORT — {scenario['release']}", ""]
    for r in results:
        report_lines.append(f"{r['id']} [{r['result']}] {r['name']} — {r['notes']}")
    report_lines.append("")
    report_lines.append(f"Sign-off: {sign_off} ({len(results) - len(failed)}/{len(results)} passed)")
    client.add_note(ticket_id, "\n".join(report_lines), private=True)

    if failed:
        client.add_note(
            ticket_id,
            f"{len(failed)} test case(s) failed — release blocked pending fix and re-test.",
            private=True,
        )
    else:
        client.update_ticket(ticket_id, status=config.STATUS_RESOLVED)
        client.close_ticket(ticket_id)

    return {
        "ticket_id": ticket_id,
        "release": scenario["release"],
        "test_cases": results,
        "summary": {
            "total": len(results),
            "passed": len(results) - len(failed),
            "failed": len(failed),
            "sign_off": sign_off,
        },
    }
