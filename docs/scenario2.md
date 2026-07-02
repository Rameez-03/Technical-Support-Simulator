# Scenario 2: ANWB Alert Not Firing on Fault Code P0A7F

## Overview

| Field | Value |
|---|---|
| Customer | ANWB Smart Driver |
| Subject | Fault code P0A7F received but breakdown prediction alert not firing |
| Type | Incident |
| Priority | High |
| Group | 2nd Line Support |
| Agent | Rameez Ahmed |
| Outcome | Resolved at 2nd line, then Closed |
| SLA result | Resolved on time (3.1h of 4h target) |

This was the second ticket I worked manually end to end in Freshdesk. The scenario: ANWB's Smart Driver platform is receiving fault code P0A7F (Hybrid Battery Deterioration) from vehicles in its hybrid fleet, but no breakdown prediction alert is being generated. The fault code is arriving and being logged correctly, which means the problem is not in the vehicle or the data pipeline. It is somewhere in the alerting layer, likely configuration.

This ticket is different from Scenario 1 in two important ways. First, there is no hardware fix available: no restart command, no physical unit to prod. The investigation has to trace through software config layers. Second, when this is resolved, it does not match anything in the known errors database, which means the root cause gets logged as a new entry for the first time.

---

## Step 1: Raised the Ticket

Created a new ticket with the ANWB fault code alert subject, Incident type, High priority, 2nd Line Support group, and tags for ANWB, software, alert-pipeline, and fault-code.

![Ticket creation form showing subject, type Incident, priority High, group 2nd Line Support, and ANWB tags](screenshot/Scenario2Ticket.png)

**Why High priority:** a breakdown prediction alert failing silently means real hybrid vehicles on ANWB's fleet are not generating alerts when a battery deterioration fault code fires. That is a live gap in roadside dispatch coverage, not a cosmetic issue. High priority sets a 4-hour SLA target.

**Why Incident not Problem:** an Incident is an unplanned interruption to a live service. A Problem in ITSM terms would be the underlying root cause after it has been formally identified and tracked separately. At ticket creation, all we know is that something has stopped working. Incident is correct here.

---

## Step 2: Investigated, One Step at a Time

I added six investigation notes following the same Action taken / Finding format as Scenario 1, plus a seventh note for the known error check.

**Note 1: Confirm the fault code is actually arriving**

![Private note 1 confirming P0A7F is present in raw data feed, ruling out ingestion issue](screenshot/Scenario2Note1.png)

This is always the first move on an alerting problem: confirm the input is there before investigating anything in the alerting layer. If P0A7F had not been present in the raw data, the problem would be upstream (vehicle, SIM, ingestion pipeline) and everything else would be irrelevant. It was present and logged correctly, so the problem is confirmed to be between ingestion and the alert firing.

**Note 2: Review the alert rule for P0A7F**

![Private note 2 confirming alert rule exists and is enabled, no syntax errors, proceeding to filter conditions](screenshot/Scenario2Note2.png)

The rule exists and is enabled. No syntax errors. This rules out the rule being broken or missing entirely, and narrows the investigation to the filter conditions on that rule.

**Note 3: Check the vehicle category filter**

![Private note 3 identifying the ICE_only filter as the root cause, hybrid vehicles excluded at rule level](screenshot/Scenario2Note3.png)

Root cause identified at Step 3. The vehicle category filter on the P0A7F alert rule is set to ICE_only. ANWB's affected vehicles are hybrid. The filter is silently excluding them before the alert can fire. No error is raised, no log entry, just no alert. This is why the fault code was visible in raw data but produced nothing downstream.

**Note 4: Determine whether ICE_only was intentional**

![Private note 4 confirming ICE_only filter is a misconfiguration, no change request or documentation for this exclusion](screenshot/Scenario2Note4.png)

Before changing anything, it is worth confirming the exclusion was not deliberate. If someone had intentionally scoped the rule to ICE vehicles for a specific reason, overriding it without checking could cause a different problem. Confirmed: HYBRID was simply never added when the rule was originally created. No documentation, no change request. Safe to fix.

**Note 5: Apply the fix**

![Private note 5 confirming filter updated to ICE and HYBRID, change applied immediately, no restart required](screenshot/Scenario2Note5.png)

Filter updated to include HYBRID alongside ICE via the platform configuration panel. No service restart needed, change applied immediately.

**Note 6: Verify the fix works**

![Private note 6 confirming alert fires on test vehicle within 4 seconds after the fix](screenshot/Scenario2Note6.png)

Applied fixes have to be verified, not assumed. A test vehicle triggered P0A7F and the breakdown prediction alert fired within 4 seconds. The pipeline is functioning correctly for hybrid vehicles.

**Note 7: Known error check**

![Private note 7 confirming no known error match, logging KE003 as a new entry for ICE_only filter default](screenshot/Scenario2Note7.png)

Cross-referenced the root cause against the known errors database. No match. The ICE_only default on the P0A7F alert rule had not been seen and documented before. This means it gets logged as KE003: a new known error for future reference. The next time any customer reports P0A7F alerts failing on hybrid vehicles, an analyst can match it against KE003 and resolve it in minutes rather than hours.

---

## Step 3: Posted the Public Resolution

Switched to Reply (public, customer-visible) to write the customer-facing explanation. The register is different from the private notes: no step numbers, no internal terminology, just the outcome and what was done.

![Public reply compose view explaining the ICE_only misconfiguration fix and verification result](screenshot/Scenario2PublicReply.png)

The reply explains the root cause in plain terms, confirms the fix, asks the customer to verify on their end, and mentions the knowledge base entry. It does not expose internal investigation details or note content.

---

## Step 4: Resolved and Closed

Changed status to Resolved, then Closed.

![Ticket row showing Resolved status, High priority, 2nd Line Support group, resolved on time](screenshot/Scenario2Solved.png)

Freshdesk confirmed "Resolved on time" automatically, the same as Scenario 1. The SLA engine tracks the gap between ticket creation and resolution against the policy for the assigned priority.

---

## What I Learned

**Software investigations require a different mental model than hardware.** In Scenario 1, the investigation pointed toward a physical unit and ended with a restart command. Here, there is nothing to restart. The investigation has to trace through logic layers: is the data arriving? Is the rule active? Is the rule syntactically correct? Are the filter conditions correct? Each step narrows the space of possible causes before anything is changed.

**Silent exclusions are the hardest faults to spot without access to config.** The ICE_only filter produced no error, no log alert, no indication that hybrid vehicles were being excluded. From the customer's perspective, the platform simply did nothing when a fault code arrived. Without access to the alert rule configuration, this would look identical to the rule not existing at all. Understanding which layer to check first (ingestion, then rule existence, then rule conditions) is what makes the investigation efficient.

**Verifying a fix is not optional.** Step 6 exists because "the config looks right" and "the alert fires correctly" are different things. A configuration change that looks correct but has a syntax issue, a caching delay, or a side effect on a related rule would pass a visual check and fail a functional one. The test vehicle verification is what turns "probably fixed" into "confirmed fixed."

**The known error check has real compounding value.** This root cause had never been documented. By logging KE003 at resolution, the next analyst who sees a P0A7F alert failure on any hybrid customer fleet has a direct match waiting for them. In Scenario 1, matching KE001 meant resolving in minutes. Scenario 2 is what created that kind of shortcut for someone else.

**ICE_only as a default is a systemic risk.** The misconfiguration here was not malicious or unusual. When the rule was created, the fleet may have been ICE-only. Hybrid vehicles were added later and no one updated the filter. This kind of silent scope mismatch between fleet composition and alert rule configuration is exactly the type of issue a known errors database is designed to catch before it becomes a repeat pattern.

---

## Improvements I Plan to Make

- **Use a real email alias for the requester** (plus-addressed Gmail) instead of the test domain so the ticket does not get tagged Undelivered in screenshots. This applies to all remaining scenarios.
- **Screenshot each individual note as it is posted** rather than capturing the full activity feed at the end. Scenario 1's per-note screenshots made the writeup more granular and easier to follow. For Scenario 2, individual note screenshots were captured and used in this document.
- **Add ANWB as a proper Freshdesk Contact record** so multiple ANWB tickets link to a consistent contact history rather than being treated as unrelated one-offs.
- **Validate alert rule filter coverage across all fault codes** as a follow-on action. If the ICE_only default was applied when P0A7F was created, the same default may exist on other rules. A sweep of all active alert rules for ICE_only filter values would be the logical next step after resolving this ticket.
