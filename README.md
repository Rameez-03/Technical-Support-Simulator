# Telematics Technical Support Simulator

A working simulation of a 2nd-line technical support pipeline for a connected-car / telematics platform serving European roadside assistance clubs. Built to demonstrate hands-on technical support skills using Freshdesk, covering the full ticket lifecycle from triage through investigation, resolution, escalation, and release verification.

Four realistic scenarios were run end-to-end against a live Freshdesk helpdesk: a hardware fault resolved at 2nd line, a software configuration fault resolved at 2nd line, an escalation to 3rd line engineering, and a Post-Release Verification Testing (PVT) sign-off. Each was completed twice: once automated through the Python pipeline, and once manually by walking through the full analyst workflow in Freshdesk, documented with screenshots.

---

## Scenarios

| # | Customer | Type | Priority | SLA | Outcome | Walkthrough |
|---|---|---|---|---|---|---|
| 1 | AA Smart Breakdown | Hardware fault (unit offline) | High | 4h | Resolved at 2nd line | [scenario1.md](docs/scenario1.md) |
| 2 | ANWB Smart Driver | Software config fault (alert not firing) | High | 4h | Resolved at 2nd line, KE003 logged | [scenario2.md](docs/scenario2.md) |
| 3 | ÖAMTC Smart Connect | Alert failure on PHEV class | Urgent | 2h | Escalated to 3rd Line Engineering | [scenario3.md](docs/scenario3.md) |
| 4 | Internal | PVT sign-off for firmware v3.2.1 | Medium | Internal | APPROVED, 8/8 tests passed | [scenario4.md](docs/scenario4.md) |

---

## In plain terms

This is a robot 2nd-line support analyst. For each scenario it:

1. **Opens a ticket** in Freshdesk, exactly as a customer-facing alert would create one.
2. **Investigates it** by posting a step-by-step trail of actions and findings as private notes, and checks a small known errors knowledge base to see if this problem has been seen before.
3. **Either resolves it** (posts the fix, closes the ticket, and logs the root cause to the knowledge base if it is new) **or escalates it** (writes a structured handoff note and hands the ticket to the 3rd Line Engineering group).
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
| 4. PVT | `pvt/pvt_runner.py` | Runs each test case, posts the full pass/fail report, creates an internal ticket, flags it Urgent if anything fails |
| 5. Reporting | `run_all.py` | Writes `sla_report_YYYYMMDD.json` and `pvt_report_YYYYMMDD.json` to `/reports` |

```
Technical-Support-Simulator/
├── README.md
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
├── docs/
│   ├── scenario1.md
│   ├── scenario2.md
│   ├── scenario3.md
│   ├── scenario4.md
│   └── screenshot/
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

Each scenario below was run manually in Freshdesk as a full analyst walkthrough: ticket created, investigation notes posted one at a time, resolution or escalation completed, and the full process documented with screenshots. The automated pipeline replicates the same sequence programmatically.

### Scenario 1 (AA): telematics unit gone dark

**Triage.** Ticket opens with subject: *"Telematics unit offline, no data transmission for 6 hours."* Priority High, SLA target 4 hours, tagged `AA`, `hardware`, `unit-offline`.

**Investigate.** Five private notes go on the ticket, one per step:

> Step 1/5
> Action taken: Check last known ping timestamp for TLM-AA-00482
> Finding: Last ping recorded at 09:14, no transmission since. Confirms reported 6-hour outage.

On the known error check, the unit ID `TLM-AA-00482` matches a pre-existing entry in the knowledge base (`KE001`: firmware process hang after overnight update), so the note also flags:

> Known error match: KE001 - Firmware process hang after overnight update
> Workaround on file: Issue remote restart command via platform

**Resolve.** A public reply (visible to the customer contact) explains the fix. Status changes to Resolved and the ticket closes. Because the root cause was already a known error, nothing new gets logged to the knowledge base. Elapsed time: **2.3h of a 4h SLA. Met.**

Full walkthrough with screenshots: [docs/scenario1.md](docs/scenario1.md)

---

### Scenario 2 (ANWB): alert not firing on a fault code

Ticket opens for a config bug where an alert rule was excluding hybrid vehicles from a breakdown prediction rule. The investigation traces through each layer (ingestion confirmed, rule confirmed active, filter conditions identified as the fault) before any change is made. The known error check finds **no match**, making this a genuinely new finding.

When the ticket resolves, the root cause gets **appended to `known_errors.json` as KE003**, the same way a real analyst would update a knowledge base after fixing something for the first time. Elapsed time: **3.1h of a 4h SLA. Met.**

Full walkthrough with screenshots: [docs/scenario2.md](docs/scenario2.md)

---

### Scenario 3 (ÖAMTC): same symptom, different vehicle class, beyond 2nd line scope

Ticket opens as Urgent (2h SLA). The investigation confirms the Scenario 2 fix is working for standard hybrids, reproduces the same failure on a PHEV, and traces it to a different fault code parsing protocol at a lower stack layer, beyond what 2nd line can fix through configuration access. Rather than resolving, the ticket gets a structured handoff note:

> ESCALATION HANDOFF: 3rd Line Engineering
>
> Summary of investigation steps taken: [all 5 steps]
> What was ruled out: alert rule config, ingestion, network
> SLA status: 1.75h elapsed of 2h target (0.25h remaining)
> Recommended next action: investigate PHEV fault code parsing algorithm, likely byte offset mismatch

The ticket is reassigned to the **3rd Line Engineering** group and set to **Pending**. Elapsed time: **1.75h of a 2h SLA. Met.**

Full walkthrough with screenshots: [docs/scenario3.md](docs/scenario3.md)

---

### Scenario 4: Firmware v3.2.1 PVT sign-off

An internal ticket runs through an 8-point test checklist covering boot connectivity, fault code ingestion, alert latency, location cadence, remote restart, SIM failover, data continuity, and version reporting. All 8 pass. Each test case is logged as a separate private note with expected result, actual result, and specific timing observations. A final sign-off note states the decision explicitly:

> PVT SUMMARY: Firmware v3.2.1
> Test cases run: 8 | Passed: 8 | Failed: 0
> Sign-off decision: APPROVED

The ticket closes. If any test had failed, priority would change to Urgent and the ticket would stay open for engineering review.

Full walkthrough with screenshots: [docs/scenario4.md](docs/scenario4.md)

---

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

## What I learned

**Freshdesk is a real production tool, not a form.** Running this project against a live trial made the difference between knowing how a helpdesk works and having used one. The SLA engine tracking status changes automatically, the private/public note distinction enforcing access control at the UI level, and SMTP delivery actually attempting to reach requester email addresses are all behaviours you only encounter by doing it for real.

**The investigation order matters as much as the investigation itself.** Across all three support tickets, the first step was always to confirm the input before inspecting the processing layer. In Scenario 1, SIM and network were ruled out before firmware state was examined. In Scenario 2, fault code ingestion was confirmed before the alert rule was touched. In Scenario 3, the existing fix was verified before anything new was investigated. This eliminates entire categories of cause cheaply before spending time on harder checks.

**Silent failures are the hardest to diagnose without knowing where to look.** The ICE_only filter in Scenario 2 produced no error. The PHEV parser byte offset mismatch in Scenario 3 produced no error. Both looked identical from the customer's perspective: something should have happened and did not. Understanding the layers (ingestion, rule existence, filter conditions, parsing algorithm) and checking them in order is what makes these tractable.

**Escalation is a skill.** Scenario 3 did not resolve because 2nd line cannot modify parsing algorithms. Recognising that boundary, reaching it through a documented investigation, and handing over with a structured brief is the correct outcome. An escalation with a thorough handoff note is more valuable than a guess-and-hope fix attempt that wastes time and erodes 3rd line's confidence in the handover.

**The known errors database compounds in value over time.** Scenario 1 resolved in 2.3 hours partly because KE001 existed. Scenario 2 created KE003. The next time P0A7F alert failures appear for any customer on a hybrid fleet, an analyst can match it immediately and apply the fix in minutes. This is the practical argument for maintaining a knowledge base: it converts individual resolution effort into reusable institutional memory.

**PVT is a proactive responsibility, not a reactive one.** The three support tickets were responses to failures that had already reached customers. The PVT ran before any customer was affected. Supporting the sign-off process for a firmware release is a 2nd-line responsibility precisely because the support team is closest to real-world unit behaviour and is best placed to catch regressions before they ship.

**Automation and manual work serve different purposes.** The Python pipeline demonstrates that the process is repeatable and consistent regardless of which analyst handles the ticket. The manual walkthrough demonstrates that the judgment calls behind each step (what to check first, when to escalate, what to say in a public reply vs a private note) are understood, not just automated. Both are in this project because both are part of the job.

---

## Skills demonstrated

- **Freshdesk:** full ticket lifecycle via the REST API: create, triage, update, reassign, close. The same tooling used in production telematics support environments.
- **ITSM ticket management:** correct use of Incident vs Problem types, priority selection, SLA target setting, and status transitions (Open, Pending, Resolved, Closed).
- **SLA management:** priority-based time targets per ticket, tracked and reported. Every ticket shows whether it was met or breached and by how much.
- **Structured troubleshooting documentation:** each investigation step logged as Action taken / Finding, the standard format for 2nd-line work that allows any analyst to pick up a ticket mid-investigation.
- **Knowledge base management:** the known errors database is queried on every ticket and automatically updated when a new root cause is found. Scenario 2 adds KE003. Scenario 1 demonstrates a fast-path resolution using the pre-existing KE001.
- **3rd line escalation:** when an issue exceeds 2nd line scope, the escalation note documents what was investigated, what was ruled out, current SLA status, and a recommended next step so engineering is not starting from scratch.
- **Post-Release Verification Testing (PVT):** structured test case checklist for a firmware release, with explicit sign-off or urgent escalation based on results.
- **Python and REST API integration:** HTTP Basic Auth against Freshdesk v2 API, JSON-driven scenario configuration, environment-based credential management, modular pipeline architecture.

---

## Notes

- Never commit a real `.env` file. It is already in `.gitignore`.
- Freshdesk's default ticket type values are `Question, Incident, Problem, Feature Request, Refund`. There is no built-in Task type, so the PVT internal ticket uses `Problem` instead.
- SLA elapsed time is taken from each scenario's `simulated_elapsed_hours` field rather than real wall-clock time. The whole pipeline runs in seconds, so this field represents how long the investigation would realistically have taken during a shift.
- The known errors match is deliberately narrow, matching on a specific affected unit ID found in the ticket description rather than loose tag or keyword overlap. Broad matching would falsely flag almost every software ticket as known and prevent the knowledge base from learning genuinely new root causes.
- Freshdesk's free trial has a ticket volume limit. Run scenarios one at a time with `--only` if you are close to it.
