# Telematics Technical Support Simulator

A working simulation of a 2nd-line technical support pipeline for a connected-car / telematics platform serving European roadside assistance clubs. Built to demonstrate hands-on technical support skills using Freshdesk, covering the full ticket lifecycle from triage through investigation, resolution, escalation, and release verification.

It runs four realistic scenarios end-to-end against a real Freshdesk helpdesk: a hardware fault resolved at 2nd line, a software/config fault resolved at 2nd line, an escalation to 3rd line engineering, and a Post-Release Verification Testing (PVT) sign-off.

---

## In plain terms

This is a robot 2nd-line support analyst. For each scenario it:

1. **Opens a ticket** in Freshdesk, exactly as a customer-facing alert would create one.
2. **Investigates it** by posting a step-by-step trail of actions and findings as private notes, and checks a small known errors knowledge base to see if this problem has been seen before.
3. **Either resolves it** (posts the fix, closes the ticket, and logs the root cause to the knowledge base if it's new) **or escalates it** (writes a structured handoff note and hands the ticket to the 3rd Line Engineering group).
4. For the release-testing scenario, it **runs a checklist of test cases** and signs off whether the release is safe to ship.

At the end, it produces two reports: an **SLA report** (was each ticket fixed inside its time target?) and a **PVT report** (did the release pass its tests?).

---

## Architecture

```
[Scenario JSON] -> Triage -> Investigate -> Resolve OR Escalate -> Report
```

| Stage | Module | What it does |
|---|---|---|
| 1. Triage | `pipeline/triage.py` | Creates the Freshdesk ticket (subject, description, priority, tags), starts the SLA clock |
| 2. Investigate | `pipeline/investigate.py` | Posts each investigation step as a private note (Action taken / Finding), checks `knowledge_base/known_errors.json` for a match |
| 3a. Resolve | `pipeline/resolve.py` | Posts the public resolution note, marks the ticket Resolved, logs SLA met/breached, appends a new known error if the root cause was not already on file, closes the ticket |
| 3b. Escalate | `pipeline/escalate.py` | Builds a structured handoff note (what was investigated, what was ruled out, SLA status, recommended next step), reassigns to 3rd Line Engineering, sets status to Pending |
| 4. PVT | `pvt/pvt_runner.py` | Runs each test case, posts the full pass/fail report, creates an internal ticket, flags it urgent if anything fails |
| 5. Reporting | `run_all.py` | Writes `sla_report_YYYYMMDD.json` and `pvt_report_YYYYMMDD.json` to `/reports` |

```
Technical-Support-Simulator/
├── README.md
├── handoff.md                       # build/design notes
├── freshdesk_client.py               # Freshdesk API wrapper
├── config.py                         # env-driven config (domain, key, group IDs, SLA defaults)
├── run_all.py                        # entry point
├── pipeline/
│   ├── triage.py
│   ├── investigate.py
│   ├── resolve.py
│   └── escalate.py
├── scenarios/
│   ├── scenario_1_hardware_offline.json
│   ├── scenario_2_fault_code_software.json
│   ├── scenario_3_escalation.json
│   └── scenario_4_pvt.json
├── pvt/
│   └── pvt_runner.py
├── knowledge_base/
│   └── known_errors.json
├── reports/                          # auto-generated per run
├── .env.example
└── requirements.txt
```

---

## Setup

### 1. Freshdesk trial
1. Sign up free at [freshdesk.com](https://freshdesk.com). You will get a domain like `yoursubdomain.freshdesk.com`.
2. **Profile Settings > API Key** - copy it.
3. **Admin > Groups** - create `2nd Line Support` (add yourself) and `3rd Line Engineering` (can stay empty). Open each group and grab the ID from the URL.
4. **Admin > Agents** - click your own agent profile and grab the ID from the URL.

### 2. Configure
```
cp .env.example .env
```
Fill in:
```
FRESHDESK_DOMAIN=yoursubdomain.freshdesk.com
FRESHDESK_API_KEY=your_api_key_here
GROUP_2ND_LINE=12345
GROUP_3RD_LINE=67890
AGENT_ID=your_agent_id
```

### 3. Install
```
pip install -r requirements.txt
```

### 4. Run
```
python run_all.py            # all four scenarios
python run_all.py --only S1  # just one scenario, useful for a live demo
```

---

## Walkthrough: a real ticket through the pipeline

This is what actually happened when the simulator ran against a live Freshdesk trial.

### Scenario 1 (AA): telematics unit gone dark

**Triage.** Ticket opens with subject: *"Telematics unit offline, no data transmission for 6 hours."* Priority High, SLA target 4 hours, tagged `AA`, `hardware`, `unit-offline`.

**Investigate.** Five private notes go on the ticket, one per step, e.g.:

> Step 1/5
> Action taken: Check last known ping timestamp for TLM-AA-00482
> Finding: Last ping recorded at 09:14, no transmission since. Confirms reported 6-hour outage.

On the known-error check, the unit ID `TLM-AA-00482` matches a pre-existing entry in the knowledge base (`KE001`: *firmware process hang after overnight update*), so the note also flags:

> Known error match: KE001 - Firmware process hang after overnight update
> Workaround on file: Issue remote restart command via platform

**Resolve.** A public note (visible to the customer contact) explains the fix. Status changes to Resolved and the ticket closes. Because the root cause was already a known error, nothing new gets logged to the knowledge base. Elapsed time: **2.3h of a 4h SLA. Met.**

### Scenario 2 (ANWB): alert not firing on a fault code

Ticket opens for a config bug where an alert rule was excluding hybrid vehicles from a breakdown-prediction rule. The known-error check finds **no match**, making it a genuinely new finding. When the ticket resolves, the root cause gets **appended to `known_errors.json` as `KE003`**, the same way a real analyst would update a knowledge base after fixing something for the first time. Elapsed time: **3.1h of a 4h SLA. Met.**

### Scenario 3 (ÖAMTC): same symptom, different vehicle class, beyond 2nd line scope

Ticket opens as Urgent (2h SLA, as these clubs run live roadside dispatch). The investigation confirms the Scenario 2 fix is working for standard hybrids, reproduces the same failure on a PHEV, and traces it to a different fault-code parsing protocol that is beyond what 2nd line can fix through configuration changes. Rather than resolving, the ticket gets a structured handoff note:

> ESCALATION HANDOFF: 3rd Line Engineering
>
> Summary of investigation steps taken: [all 5 steps]
> What was ruled out: [findings from steps 1-4]
> SLA status: 1.75h elapsed of 2h target (0.25h remaining)
> Recommended next action: [root cause and what 3rd line needs to investigate]

The ticket is reassigned to the **3rd Line Engineering** group and set to **Pending**.

### Scenario 4: Firmware v3.2.1 PVT sign-off

An internal ticket runs through an 8-point test checklist covering boot connectivity, fault code ingestion, alert latency, location cadence, remote restart, SIM failover, data continuity, and version reporting. All 8 pass, the full report is posted as a private note, and the ticket closes with a sign-off of **APPROVED**. If any test had failed, the simulator would flag the ticket Urgent and leave it open for review instead.

### The reports

`reports/sla_report_20260629.json`:
```json
{
  "summary": {
    "total_tickets": 3,
    "sla_met": 3,
    "sla_breached": 0,
    "escalated": 1,
    "resolved_2nd_line": 2
  }
}
```

`reports/pvt_report_20260629.json`:
```json
{
  "summary": { "total": 8, "passed": 8, "failed": 0, "sign_off": "APPROVED" }
}
```

---

## Skills demonstrated

- **Freshdesk:** full ticket lifecycle via the REST API: create, triage, update, reassign, close. The same tooling used in production telematics support environments.
- **SLA management:** priority-based time targets per ticket, tracked and reported. Every ticket shows whether it was met or breached and by how much.
- **Structured troubleshooting documentation:** each investigation step is logged as Action taken / Finding, the standard format for 2nd-line work that allows any analyst to pick up a ticket mid-investigation.
- **Knowledge base management:** the known-errors DB is queried on every ticket and automatically updated when a new root cause is found (Scenario 2 adds `KE003`). Scenario 1 demonstrates a fast-path resolution using a pre-existing entry (`KE001`).
- **3rd line escalation:** when an issue exceeds 2nd line scope, the escalation note documents what was investigated, what was ruled out, current SLA status, and a recommended next step so engineering is not starting from scratch.
- **Post-Release Verification Testing (PVT):** structured test case checklist for a firmware release, with automatic sign-off or urgent escalation based on results.

---

## Notes

- Never commit a real `.env` file. It is already in `.gitignore`.
- Freshdesk's default ticket type values are `Question, Incident, Problem, Feature Request, Refund`. There is no built-in Task type, so the PVT internal ticket uses `Problem` instead.
- SLA elapsed time is taken from each scenario's `simulated_elapsed_hours` field rather than real wall-clock time. The whole pipeline runs in seconds, so this field represents how long the investigation would realistically have taken during a shift.
- The known-errors match is deliberately narrow, matching on a specific affected unit ID found in the ticket description rather than loose tag/keyword overlap. Broad matching would falsely flag almost every software ticket as known and prevent the knowledge base from learning genuinely new root causes.
- Freshdesk's free trial has a ticket volume limit. Run scenarios one at a time with `--only` if you are close to it.
