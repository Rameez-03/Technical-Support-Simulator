# Scenario 3: ÖAMTC P0A7F Alert Failure on PHEV Class (Escalation)

## Overview

| Field | Value |
|---|---|
| Customer | ÖAMTC Smart Connect |
| Ticket type | Incident |
| Priority | Urgent |
| SLA target | 2 hours |
| Outcome | Escalated to 3rd Line Engineering |
| SLA result | Met (1.75h elapsed, escalated before breach) |

ÖAMTC is reporting the same P0A7F alert failure seen in Scenario 2, but this time on PHEV (Plug-in Hybrid Electric Vehicle) class vehicles. The fix applied in Scenario 2 (updating the HYBRID filter on the alert rule) is already confirmed live and working correctly for standard hybrids. The failure is persisting specifically on PHEVs despite the fix being in place, which means this is a different underlying problem.

This scenario demonstrates the escalation path: a 2nd-line analyst investigates fully, identifies that the root cause is in the platform's fault code parsing layer (beyond configuration access), writes a structured handoff note, and reassigns the ticket to 3rd Line Engineering before the SLA clock runs out.

---

## Step 1: Create the Ticket

In Freshdesk, click **New Ticket** and fill in the following:

| Field | Value |
|---|---|
| Subject | P0A7F alert failure persisting on PHEV vehicle class after HYBRID filter fix |
| Description | ÖAMTC Smart Connect reporting that fault code P0A7F (Hybrid Battery Deterioration) is still not triggering breakdown prediction alerts on PHEV vehicles. The HYBRID vehicle category filter fix applied to the ANWB case is confirmed active. Issue is specific to PHEV class vehicles. |
| Requester email | smartconnect-ops@oeamtc-test.com |
| Type | Incident |
| Priority | Urgent |
| Group | 2nd Line Support |
| Tags | OEAMTC, software, alert-pipeline, fault-code, PHEV, escalation |

Click **Submit**.

Note: this ticket opens as **Urgent** with a **2-hour SLA**. ÖAMTC runs live roadside dispatch and cannot tolerate extended gaps in breakdown prediction coverage.

![Ticket created in Freshdesk showing subject, priority Urgent, group 2nd Line Support, and status Open](screenshot/s3-01-ticket-created.png)

---

## Step 2: Add Investigation Notes (Private)

Open the ticket. For each note below, click **Add Note**, tick **Private Note**, paste the text, and save. Add them one at a time.

---

**Note 1 of 5**
```
Step 1/5
Action taken: Confirm the HYBRID filter fix from the ANWB case (Scenario 2) is active and working for standard hybrid vehicles.
Finding: Confirmed. The HYBRID category filter update is live. Test on a standard hybrid vehicle shows P0A7F alert firing correctly within expected latency. The existing fix is not the problem here.
```

**Note 2 of 5**
```
Step 2/5
Action taken: Reproduce the alert failure on a PHEV class vehicle.
Finding: Reproduced. A PHEV test vehicle transmitted fault code P0A7F. Despite the HYBRID filter being active, no breakdown prediction alert was generated. The failure is confirmed as PHEV-specific.
```

**Note 3 of 5**
```
Step 3/5
Action taken: Review PHEV-specific fault code parsing configuration.
Finding: PHEV vehicles use an extended fault code frame format that differs from standard hybrid vehicles. This extended format does not appear to be covered by the existing alert rule parsing configuration.
```

**Note 4 of 5**
```
Step 4/5
Action taken: Check platform logs for parsing errors on PHEV battery management fault codes.
Finding: Platform logs show parser exceptions on PHEV battery management frames. The fault code byte offset for PHEV differs from the standard hybrid spec. The parser is failing silently on these frames rather than raising a visible error.
```

**Note 5 of 5**
```
Step 5/5
Action taken: Determine whether this can be resolved at 2nd line through configuration changes.
Finding: Confirmed out of scope for 2nd line. The root cause is in the fault code parsing algorithm itself, not in the alert rule configuration. Modifying the parser requires access to the platform's core processing layer. Escalation to 3rd Line Engineering is required.
```

![Activity feed showing all 5 investigation notes](screenshot/s3-02-investigation-notes.png)

---

## Step 3: Add the Escalation Handoff Note (Private)

Add one final private note structured as a formal handoff for the 3rd Line Engineering team. This note should give them everything they need without having to re-read the full ticket thread.

```
ESCALATION HANDOFF: 3rd Line Engineering

Summary of investigation steps taken:
1. Confirmed the HYBRID filter fix from the ANWB case is live and working for standard hybrids.
2. Reproduced the alert failure on a PHEV test vehicle. Failure is PHEV-specific and confirmed.
3. Reviewed PHEV fault code parsing configuration. PHEV frames use an extended format not covered by current parsing rules.
4. Checked platform logs. Parser exceptions confirmed on PHEV battery management frames. Byte offset mismatch between PHEV spec and standard hybrid parser.
5. Confirmed this is beyond 2nd line configuration access. Root cause is in the parsing algorithm layer.

What was ruled out:
- Alert rule configuration (HYBRID filter is active and correct for standard hybrids)
- Fault code ingestion (P0A7F is arriving and being logged correctly from PHEV vehicles)
- Network or SIM issues (not relevant, data is reaching the platform)

SLA status: 1.75 hours elapsed of a 2-hour Urgent target. 0.25 hours remaining at time of escalation.

Recommended next action: investigate the fault code parsing algorithm for PHEV battery management frames. The parser appears to be using the standard ISO 15765 hybrid byte offset rather than the extended PHEV variant. A parser rule update or a new parsing profile for PHEV class may be required.

All investigation notes are attached to this ticket. Customer (OEAMTC) has not yet been updated pending 3rd line diagnosis.
```

![Escalation handoff note posted as a private note on the ticket](screenshot/s3-03-escalation-note.png)

---

## Step 4: Reassign to 3rd Line Engineering

With the handoff note in place, reassign the ticket:

1. Find the **Group** field (usually in the ticket properties panel on the right side).
2. Change it from **2nd Line Support** to **3rd Line Engineering**.
3. Change the ticket **Status** to **Pending**.
4. Save the changes.

The ticket is now in the 3rd Line Engineering queue. It is not resolved. It is pending their investigation.

![Ticket properties showing Group changed to 3rd Line Engineering and status Pending](screenshot/s3-04-reassigned.png)

---

## Step 5: Final Screenshot

Take a screenshot of the full ticket timeline: all 5 investigation notes, the escalation handoff note, and the current status showing Pending with the 3rd Line Engineering group assigned.

![Full ticket timeline with all notes and Pending status assigned to 3rd Line Engineering](screenshot/s3-05-ticket-pending.png)

---

## SLA and Outcome

| Metric | Value |
|---|---|
| SLA target | 2 hours (Urgent) |
| Simulated time elapsed | 1.75 hours |
| SLA met | Yes (escalated with 0.25h remaining) |
| Escalated to 3rd line | Yes |
| Resolution | Pending 3rd line investigation |

---

## What This Demonstrates

**Knowing when to escalate:** 2nd-line support is not expected to fix everything. The skill is knowing when you have reached the boundary of what configuration access allows, and escalating before the SLA clock runs out rather than after. The decision to escalate here is made at Step 5, with 0.25 hours remaining, not after the breach.

**Structured handoff:** the escalation note is not a message saying "I can not fix this, over to you." It documents exactly what was tried, what was ruled out, the current SLA status, and a specific technical recommendation for what 3rd line should look at. The receiving team can read the handoff note and start their investigation immediately without re-tracing work that has already been done.

**SLA awareness under urgency:** Urgent priority means a 2-hour window, not 4 hours. The investigation is more focused and the escalation decision comes earlier because there is less time. This mirrors real 2nd-line work where the priority level directly influences the pace and depth of investigation before passing to the next team.

**Distinguishing similar problems:** this is the same fault code, the same symptom, and the same customer as Scenario 2 on the surface. The investigation correctly identifies that the root cause is different (parsing algorithm vs filter misconfiguration) and treats it as a separate, harder problem requiring a different escalation path rather than applying the same fix and hoping for the best.
