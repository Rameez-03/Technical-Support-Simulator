# Scenario 4: Post-Release Verification Testing (PVT) - Firmware v3.2.1

## Overview

| Field | Value |
|---|---|
| Type | Internal release quality gate |
| Ticket type | Problem (internal record) |
| Priority | Medium (escalates to Urgent if any test fails) |
| Release | Firmware v3.2.1 for telematics units |
| Agent | Rameez Ahmed |
| Test cases | 8 |
| Outcome | APPROVED, all 8 tests passed, ticket Closed |

This scenario is different from the three support tickets. No customer reported a problem. There is no requester waiting for a reply. This is a structured internal process run by the 2nd-line support team before a new firmware version goes live on the entire customer-facing telematics unit fleet.

The support team owns PVT because they work with the units and the platform every day. A firmware release can pass all development and QA tests and still break real-world behaviour that only shows up in an integrated environment. The support team is closest to what normal looks like, so they are best placed to catch regressions before customers do.

Eight test cases covering the critical functions of the telematics unit. All must pass for the release to be approved. If any fail, the ticket is flagged Urgent, left open, and engineering is notified to investigate before re-testing.

---

## Step 1: Raised the Internal Ticket

Created the ticket with Problem type rather than Incident, Medium priority, and the PVT-specific tags. No customer email, no external contact. The requester field uses an internal release management address to indicate this is an internally driven process.

![Internal PVT ticket created showing subject PVT Sign-Off Firmware v3.2.1, type Problem, priority Medium, group 2nd Line Support, tags pvt firmware release-verification](screenshot/Scenario4Ticket.png)

**Why Problem and not Incident:** an Incident is an unplanned interruption to a live service reported by or affecting a customer. PVT is a planned internal process. Problem is the closest available type in Freshdesk's trial tier (there is no native Task type) and is accurate in the sense that the support team is proactively verifying that no problems exist before the release ships.

**Why Medium priority at the start:** the release has not failed yet. Medium keeps it in the normal queue without displacing active customer-reported issues. If any test case had failed, the priority would change to Urgent immediately, because a firmware release about to go to thousands of vehicles that has a confirmed failure is not a Medium-priority situation.

---

## Step 2: Ran Each Test Case and Logged Results

Nine private notes in total: eight test case results and one sign-off summary. All private. There is no public reply on this ticket at any point.

**Note 1: TC01 - Unit connects to platform within 60 seconds of boot**

![Private note 1 showing TC01 result PASS, connection confirmed at 47 seconds](screenshot/Scenario4Note1.png)

The most fundamental test. If the unit cannot connect to the platform after a firmware update, nothing else matters. Passed at 47 seconds, within the 60-second threshold.

**Note 2: TC02 - Fault code P0300 received and logged by platform**

![Private note 2 showing TC02 result PASS, P0300 visible in platform at 6 seconds post-transmission](screenshot/Scenario4Note2.png)

Verifies the fault code ingestion pipeline is intact after the firmware change. A firmware update that breaks fault code transmission would silently remove the platform's ability to generate any breakdown alerts. Passed at 6 seconds.

**Note 3: TC03 - Breakdown prediction alert fires on P0300 within 30 seconds**

![Private note 3 showing TC03 result PASS, alert generated 18 seconds after code receipt](screenshot/Scenario4Note3.png)

End-to-end verification of the alert pipeline: fault code received, processed, alert generated and routed correctly. This is the most customer-critical function of the platform. Passed at 18 seconds.

**Note 4: TC04 - Real-time location data transmitting at 30-second interval**

![Private note 4 showing TC04 result PASS, location updates at 29 to 31 second cadence across 10-minute window](screenshot/Scenario4Note4.png)

Location data cadence is what enables roadside dispatch to track vehicle position in real time. A firmware change that silently altered the transmission interval would degrade dispatch accuracy without raising any fault codes. Tested across a 10-minute window. Cadence stable at 29 to 31 seconds, within acceptable tolerance.

**Note 5: TC05 - Remote restart command accepted and executed**

![Private note 5 showing TC05 result PASS, unit restarted 11 seconds after command, back online within 45 seconds](screenshot/Scenario4Note5.png)

Remote restart is the primary remote remediation tool for units that stop transmitting, as demonstrated in Scenario 1. A firmware update that broke command reception would remove the ability to recover hung units without a physical site visit. Passed at 11 seconds.

**Note 6: TC06 - SIM card failover activates on primary signal loss**

![Private note 6 showing TC06 result PASS, secondary SIM active 22 seconds after primary signal loss](screenshot/Scenario4Note6.png)

Units in areas with poor primary network coverage rely on SIM failover to maintain continuous data transmission. Tested by simulating primary signal loss. Secondary SIM activated at 22 seconds, data transmission continued without interruption beyond the failover window. Passed.

**Note 7: TC07 - Data transmission resumes after restart with no data loss**

![Private note 7 showing TC07 result PASS, no missing data points outside the restart window, continuity confirmed](screenshot/Scenario4Note7.png)

Verifies that a remote restart does not create gaps in the historical data record. A unit that loses data across a restart event leaves holes in the platform's fault code and location history, which affects incident reconstruction and SLA reporting. No missing data points outside the restart window itself. Passed.

**Note 8: TC08 - Firmware version correctly reported in platform dashboard**

![Private note 8 showing TC08 result PASS, dashboard displays v3.2.1 for all units in test group](screenshot/Scenario4Note8.png)

Confirms the firmware version string is being reported accurately after the update. If the dashboard showed the wrong version, fleet operators would have no reliable way to confirm which units were on the new firmware, making any future rollback or targeted investigation unreliable. Dashboard displays v3.2.1 correctly. Passed.

---

## Step 3: Posted the Sign-Off Summary

The ninth and final note is the formal sign-off. All 8 passed, so the decision is APPROVED.

![Sign-off summary note showing 8 test cases run, 8 passed, 0 failed, sign-off decision APPROVED, firmware v3.2.1 cleared for production rollout](screenshot/Scenario4Note9.png)

The decision is stated explicitly: APPROVED. Not implied by a lack of failures, not left for someone else to infer from the test case notes. The note is the formal handoff to the operations team that this firmware version is safe to push to production.

If any test had failed, this note would instead state BLOCKED, identify exactly which test case failed and what the observed behaviour was, and the ticket priority would change to Urgent before engineering was notified.

---

## Step 4: Resolved and Closed

All 8 tests passed. Changed status to Resolved, then Closed.

The ticket closes cleanly with all 9 notes in the timeline forming a complete, auditable record of the PVT run.

---

## Test Case Summary

| ID | Test Case | Result |
|---|---|---|
| TC01 | Unit connects to platform within 60s of boot | PASS (47s) |
| TC02 | Fault code P0300 received and logged | PASS (6s) |
| TC03 | Breakdown prediction alert fires on P0300 within 30s | PASS (18s) |
| TC04 | Real-time location transmitting at 30s interval | PASS (29-31s cadence) |
| TC05 | Remote restart command accepted and executed | PASS (11s) |
| TC06 | SIM failover activates on primary signal loss | PASS (22s) |
| TC07 | Data transmission resumes post-restart with no loss | PASS |
| TC08 | Firmware version correctly reported in dashboard | PASS (v3.2.1 confirmed) |

Overall: 8/8 passed. Release status: **APPROVED**.

---

## What I Learned

**PVT is a proactive responsibility, not a reactive one.** The three support tickets in this project were all responses to something that had already broken for a customer. PVT runs before anything breaks. It is the support team acting as the last line of defence between a firmware release and the customer fleet. Understanding the difference between reactive incident response and proactive quality gating is important for anyone working in a 2nd-line support role.

**Test case structure matters as much as the result.** Each note follows the same format: test case ID, name, expected result, actual result, and observations with specific numbers. This is not a pass/fail spreadsheet. It is an evidence trail. If a customer reports an issue three weeks after this firmware was deployed, the PVT record shows exactly what was tested, what was observed, and when. "TC01 PASS" tells you nothing. "Connection confirmed at 47 seconds, unit authenticated and registered correctly" tells you exactly what was verified.

**The sign-off decision must be explicit.** The APPROVED decision in Note 9 is a formal statement, not a summary. In a real release cycle, this note is what the operations team waits for before pushing the firmware to production. An implicit sign-off ("all tests look fine") creates ambiguity about who made the decision and whether it was intentional. An explicit one creates accountability and a clear audit trail.

**Knowing what each test is protecting against makes the test meaningful.** TC05 (remote restart) exists because Scenario 1 showed that remote restart is the primary recovery tool for hung units. TC06 (SIM failover) exists because units in low-coverage areas depend on it for continuity. Running these as checkbox exercises without understanding what failure would look like produces a PVT record that looks identical to one where the tests were genuinely verified. The observations field in each note is where that understanding shows.

**The escalation path on failure is as important as the happy path.** This run resulted in APPROVED. But designing the process means knowing exactly what happens if it does not: priority changes to Urgent, ticket stays open, engineering is notified with the specific failing test case and observed behaviour as the starting point for their investigation. A PVT process with no defined failure path is not a quality gate, it is a formality.

---

## Improvements I Plan to Make

- **Add a FAIL scenario version of this walkthrough** to demonstrate the escalation path when a test case does not pass. The current documentation only covers the all-pass outcome.
- **Version the test case list** so that future firmware releases have a clear record of which test cases applied to which version. TC01 through TC08 cover v3.2.1. A different firmware version might require different or additional test cases.
- **Set a Freshdesk SLA policy for internal PVT tickets** that reflects the actual time constraint: a PVT run should complete within a defined window before the release deployment window opens.
- **Create a Freshdesk macro for the PVT note template** so the test case format (TC ID, expected, result, observations) is consistent across every analyst who runs a PVT, rather than being typed out from memory.
- **Link the PVT ticket to the related firmware release record** using Freshdesk's related-ticket linking, so the audit trail connects the sign-off ticket to any subsequent incident tickets that reference the same firmware version.
