# Scenario 2: ANWB Alert Not Firing on Fault Code P0A7F

## Overview

| Field | Value |
|---|---|
| Customer | ANWB Smart Driver |
| Ticket type | Incident |
| Priority | High |
| SLA target | 4 hours |
| Outcome | Resolved at 2nd line |
| SLA result | Met (3.1h elapsed) |

ANWB's Smart Driver platform is receiving fault code P0A7F (Hybrid Battery Deterioration) from vehicles in its hybrid fleet, but no breakdown prediction alert is being generated. The fault code is arriving correctly, so the problem lies somewhere between ingestion and alerting. This scenario demonstrates a software configuration investigation, a new root cause discovery (no match in the known errors database), and a fix applied and verified before closure. The root cause is logged to the knowledge base as a new entry for future reference.

---

## Step 1: Create the Ticket

In Freshdesk, click **New Ticket** and fill in the following:

| Field | Value |
|---|---|
| Subject | Fault code P0A7F received but breakdown prediction alert not firing |
| Description | ANWB Smart Driver reporting that fault code P0A7F (Hybrid Battery Deterioration) is visible in raw data but no breakdown prediction alert is being generated. Affects hybrid vehicle fleet segment. |
| Requester email | smartdriver-ops@anwb-test.com |
| Type | Incident |
| Priority | High |
| Group | 2nd Line Support |
| Tags | ANWB, software, alert-pipeline, fault-code |

Click **Submit**.

![Ticket created in Freshdesk showing subject, priority High, group 2nd Line Support, and status Open](screenshot/s2-01-ticket-created.png)

---

## Step 2: Add Investigation Notes (Private)

Open the ticket. For each note below, click **Add Note**, make sure **Private Note** is ticked, paste the text, and save. Add them one at a time.

---

**Note 1 of 7**
```
Step 1/6
Action taken: Confirm fault code P0A7F is being received and logged on the platform.
Finding: P0A7F confirmed present in raw vehicle data feed, logged correctly with timestamp. The data is arriving cleanly. This rules out a connectivity or ingestion issue upstream of the alert layer.
```

**Note 2 of 7**
```
Step 2/6
Action taken: Review alert rule configuration for fault code P0A7F.
Finding: Alert rule exists and is enabled for P0A7F. No syntax errors in the rule definition. Proceeding to inspect filter conditions.
```

**Note 3 of 7**
```
Step 3/6
Action taken: Compare the vehicle category filter on the alert rule against the affected vehicle type.
Finding: Rule's vehicle category filter is set to ICE_only. Affected vehicles are hybrid. The filter is excluding hybrid vehicles at the rule level before the alert can fire. Root cause identified.
```

**Note 4 of 7**
```
Step 4/6
Action taken: Determine whether the ICE_only filter is a misconfiguration or an intentional exclusion.
Finding: Confirmed misconfiguration. HYBRID category was never added when the rule was originally created. No change request or documentation exists to suggest this exclusion was deliberate.
```

**Note 5 of 7**
```
Step 5/6
Action taken: Update the vehicle category filter on the P0A7F alert rule to include HYBRID.
Finding: Filter updated to ICE + HYBRID via the platform configuration panel. Change applied immediately, no service restart required.
```

**Note 6 of 7**
```
Step 6/6
Action taken: Verify the alert fires correctly on a test vehicle after the fix.
Finding: Test vehicle triggered fault code P0A7F. Breakdown prediction alert fired within 4 seconds. Alert pipeline confirmed functioning for hybrid vehicle class.
```

**Note 7 of 7 (Known Error Check)**
```
Known error check: No match found in the existing known errors database for this root cause.
New finding: the P0A7F alert rule defaults to ICE_only vehicle category, silently excluding hybrid vehicles. This root cause has not been documented before. Logging as a new known error entry for future reference so any recurrence can be resolved faster.
New entry: KE003 - P0A7F alert rule excludes hybrid vehicle category by default.
```

![Activity feed showing all 7 private notes in chronological order](screenshot/s2-02-investigation-notes.png)

---

## Step 3: Post the Resolution (Public Reply)

Click **Reply** (public, customer-visible). Paste the following:

```
Update for ANWB Smart Driver Platform Operations.

Investigation confirmed that fault code P0A7F was being received and logged correctly on the platform. The issue was in the alert rule configuration: the vehicle category filter was set to ICE_only by default, which silently excluded hybrid vehicles from triggering the breakdown prediction alert.

Fix applied: the filter has been updated to include HYBRID alongside ICE. The alert pipeline has been verified on a test vehicle, with the breakdown prediction alert firing within 4 seconds of fault code receipt.

Please confirm alert notifications are now being received as expected across the ANWB hybrid fleet. If any specific vehicle is still not generating alerts, please raise a follow-up ticket referencing this one.

Root cause logged to the known errors database for future reference.
```

Change the ticket **Status** to **Resolved**.

![Public resolution reply and ticket status showing Resolved](screenshot/s2-03-resolution-note.png)

---

## Step 4: Close the Ticket

Change the status to **Closed**. Take a final screenshot showing the complete ticket timeline: the ticket header with priority and group, all 7 private notes, the public resolution reply, and the Closed status.

![Full ticket timeline showing creation, all notes, resolution reply, and Closed status](screenshot/s2-04-ticket-closed.png)

---

## Knowledge Base: New Entry Logged

This scenario resulted in a new known error entry being added to the knowledge base. Unlike Scenario 1, where the problem was already documented, this is a genuine first occurrence.

| Field | Value |
|---|---|
| ID | KE003 |
| Title | P0A7F alert rule excludes hybrid vehicle category by default |
| Root cause | Alert rule vehicle category filter defaults to ICE_only, excluding hybrid vehicles |
| Workaround | Update filter to include HYBRID in the alert rule configuration |
| Affected customer | ANWB |

![knowledge_base/known_errors.json showing the new KE003 entry appended](screenshot/s2-05-knowledge-base-updated.png)

---

## SLA and Outcome

| Metric | Value |
|---|---|
| SLA target | 4 hours |
| Simulated time elapsed | 3.1 hours |
| SLA met | Yes |
| Escalated to 3rd line | No |
| New known error logged | Yes (KE003) |

---

## What This Demonstrates

**Systematic elimination:** the investigation does not jump straight to the alert rule. It first confirms the fault code is arriving correctly, which narrows the problem to the alert layer before any configuration is touched. This is the difference between fixing the right thing and making random changes.

**Root cause vs symptom:** the symptom is "alert not firing." The root cause is "filter set to ICE_only by default, never updated for hybrid fleets." Documenting this distinction matters because the same misconfiguration could exist on other fault codes and other customers' alert rules.

**Knowledge base contribution:** because this was a new finding, it gets logged. The next time P0A7F alerts fail for any customer, a 2nd-line analyst can match it immediately against KE003 and apply the fix in minutes rather than hours. This is the compounding value of maintaining a known errors database.

**SLA outcome:** resolved in 3.1 hours of a 4-hour target. Close enough to the limit to highlight that software investigations take longer than hardware restarts, but within target.
