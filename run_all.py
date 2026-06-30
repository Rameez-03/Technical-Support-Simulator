"""Entry point — runs the Drvn support scenarios against Freshdesk and
generates the SLA + PVT sign-off reports.

Usage:
    python run_all.py            # run all four scenarios
    python run_all.py --only S1  # run a single scenario (useful for demos)
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from freshdesk_client import FreshdeskClient
from pipeline.triage import triage
from pipeline.investigate import investigate
from pipeline.resolve import resolve
from pipeline.escalate import escalate
from pvt.pvt_runner import run_pvt

ROOT = Path(__file__).resolve().parent
SCENARIOS_DIR = ROOT / "scenarios"
REPORTS_DIR = ROOT / "reports"

SUPPORT_SCENARIOS = {
    "S1": "scenario_1_hardware_offline.json",
    "S2": "scenario_2_fault_code_software.json",
    "S3": "scenario_3_escalation.json",
}
PVT_SCENARIO_ID = "S4"
PVT_SCENARIO = "scenario_4_pvt.json"


def _load_scenario(filename):
    with open(SCENARIOS_DIR / filename) as f:
        return json.load(f)


def run_support_scenario(scenario, client):
    ticket_state = triage(scenario, client)
    investigation_result = investigate(scenario, ticket_state, client)

    if investigation_result["escalate"]:
        return escalate(scenario, ticket_state, investigation_result, client)
    return resolve(scenario, ticket_state, investigation_result, client)


def build_sla_report(sla_tickets):
    return {
        "report_date": datetime.now().strftime("%Y-%m-%d"),
        "tickets": sla_tickets,
        "summary": {
            "total_tickets": len(sla_tickets),
            "sla_met": sum(1 for t in sla_tickets if t["sla_met"]),
            "sla_breached": sum(1 for t in sla_tickets if not t["sla_met"]),
            "escalated": sum(1 for t in sla_tickets if t["escalated"]),
            "resolved_2nd_line": sum(1 for t in sla_tickets if not t["escalated"]),
        },
    }


def build_pvt_report(pvt_result):
    return {
        "report_date": datetime.now().strftime("%Y-%m-%d"),
        "release": pvt_result["release"],
        "tester": "2nd_line_support",
        "test_cases": pvt_result["test_cases"],
        "summary": pvt_result["summary"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--only", choices=["S1", "S2", "S3", "S4"],
        help="Run a single scenario instead of the full set (useful for demos).",
    )
    args = parser.parse_args()

    client = FreshdeskClient()
    REPORTS_DIR.mkdir(exist_ok=True)
    today = datetime.now().strftime("%Y%m%d")

    scenario_ids = [args.only] if args.only else list(SUPPORT_SCENARIOS) + [PVT_SCENARIO_ID]

    sla_tickets = []
    pvt_result = None

    for scenario_id in scenario_ids:
        if scenario_id == PVT_SCENARIO_ID:
            scenario = _load_scenario(PVT_SCENARIO)
            print(f"\n=== {scenario['scenario_id']} — PVT: {scenario['release']} ===")
            pvt_result = run_pvt(scenario, client)
        else:
            scenario = _load_scenario(SUPPORT_SCENARIOS[scenario_id])
            print(f"\n=== {scenario['scenario_id']} — {scenario['customer']} ===")
            sla_tickets.append(run_support_scenario(scenario, client))

    if sla_tickets:
        sla_report = build_sla_report(sla_tickets)
        sla_path = REPORTS_DIR / f"sla_report_{today}.json"
        with open(sla_path, "w") as f:
            json.dump(sla_report, f, indent=2)
        print(f"\nSLA report written to {sla_path}")
        print(json.dumps(sla_report["summary"], indent=2))

    if pvt_result:
        pvt_report = build_pvt_report(pvt_result)
        pvt_path = REPORTS_DIR / f"pvt_report_{today}.json"
        with open(pvt_path, "w") as f:
            json.dump(pvt_report, f, indent=2)
        print(f"\nPVT report written to {pvt_path}")
        print(json.dumps(pvt_report["summary"], indent=2))


if __name__ == "__main__":
    main()
