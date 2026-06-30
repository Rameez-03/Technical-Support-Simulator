# Scenario 4: Post-Release Verification Testing (PVT) - Firmware v3.2.1

## Overview

| Field | Value |
|---|---|
| Type | Internal release task |
| Ticket type | Problem (internal record) |
| Priority | Medium (escalates to Urgent if any test fails) |
| Release | Firmware v3.2.1 for telematics units |
| Test cases | 8 |
| Outcome | APPROVED - all 8 tests passed |

This scenario is different from the three support tickets. It is not a customer-reported problem. It is an internal quality gate run by the support team before a new firmware version goes live on the telematics unit fleet. If any test case fails, the release is blocked and the ticket is flagged Urgent for review. If all pass, the ticket closes with a formal sign-off.

PVT is a standard responsibility in 2nd-line telematics support because the support team is closest to the real-world behaviour of the units and is best placed to verify that a release works end to end before it reaches customer fleets.

---

## Step 1: Create the Internal Ticket

In Freshdesk, click **New Ticket** and fill in the following:

| Field | Value |
|---|---|
| Subject | PVT Sign-Off: Firmware v3.2.1 Production Release |
| Description | Post-Release Verification Testing for telematics unit firmware v3.2.1. All test cases must pass before this release is approved for production rollout to customer fleets. |
| Requester email | release-management@telematics-internal.com |
| Type | Problem |
| Priority | Medium |
| Group | 2nd Line Support |
| Tags | pvt, firmware, release-verification |

Click **Submit**.

Note: the ticket type is **Problem** rather than Incident because this is an internal quality record, not a customer-reported fault. Freshdesk's free trial does not include a native Task type, so Problem is the closest appropriate type.

![Internal PVT ticket created showing subject, priority Medium, type Problem, and status Open](screenshot/s4-01-ticket-created.png)

---

## Step 2: Run the Test Cases and Log Results (Private Notes)

For each test case below, add a **private note** with the result. The note format is: test case ID, name, expected result, actual result, and any observations. Add them one at a time.

---

**Note 1 of 9**
```
TC01: Unit connects to platform within 60 seconds of boot
Expected: Connection confirmed within 60s
Result: PASS
Observations: Connection confirmed at 47 seconds. Unit authenticated and registered on the platform correctly.
```

**Note 2 of 9**
```
TC02: Fault code P0300 received and logged by platform
Expected: P0300 visible in platform within 10 seconds of transmission
Result: PASS
Observations: P0300 visible in platform at 6 seconds post-transmission. Fault code ingestion pipeline functioning correctly.
```

**Note 3 of 9**
```
TC03: Breakdown prediction alert fires on fault code P0300 within 30 seconds
Expected: Alert generated with timestamp within 30s of code receipt
Result: PASS
Observations: Alert generated 18 seconds after code receipt. Alert content and routing verified correct.
```

**Note 4 of 9**
```
TC04: Real-time location data transmitting at correct 30-second interval
Expected: Location updates confirmed at 30-second cadence
Result: PASS
Observations: Location updates observed at 29 to 31 second intervals across a 10-minute test window. Cadence within acceptable tolerance.
```

**Note 5 of 9**
```
TC05: Remote restart command accepted and executed by unit
Expected: Unit restarts within 15 seconds of command being issued
Result: PASS
Observations: Unit restarted 11 seconds after command issued. Platform confirmed unit back online and transmitting within 45 seconds of restart.
```

**Note 6 of 9**
```
TC06: SIM card failover activates when primary signal is lost
Expected: Secondary SIM active within 30 seconds of primary signal loss
Result: PASS
Observations: Secondary SIM activated 22 seconds after primary signal loss was simulated. Data transmission continued without interruption beyond the failover window.
```

**Note 7 of 9**
```
TC07: Data transmission resumes after restart with no data loss
Expected: No gap in data stream beyond the expected restart window
Result: PASS
Observations: Data stream reviewed across the restart event. No missing data points outside the restart window itself. Continuity confirmed.
```

**Note 8 of 9**
```
TC08: Firmware version correctly reported in platform dashboard
Expected: Dashboard displays v3.2.1
Result: PASS
Observations: Platform dashboard correctly shows firmware version v3.2.1 for all units in the test group. Version string matches release build exactly.
```

![Activity feed showing all 8 test case result notes logged sequentially](screenshot/s4-02-test-case-notes.png)

---

## Step 3: Post the Sign-Off Summary (Private Note)

Add a final private note summarising the overall result:

**Note 9 of 9**
```
PVT SUMMARY: Firmware v3.2.1

Test cases run: 8
Passed: 8
Failed: 0

Sign-off decision: APPROVED

All test cases passed within expected parameters. No regressions identified. Firmware v3.2.1 is cleared for production rollout to customer telematics unit fleets.

Tester: 2nd Line Support
```

![Sign-off summary note showing 8/8 passed and APPROVED decision](screenshot/s4-03-signoff-note.png)

---

## Step 4: Resolve and Close the Ticket

Since all tests passed, this release is approved. Change the ticket status to **Resolved**, then **Closed**.

If any test case had failed, the correct action would be to change priority to **Urgent** and leave the ticket **Open**, flagging it for the engineering team to review and fix before re-testing.

![Ticket showing Closed status with all notes and sign-off visible in the timeline](screenshot/s4-04-ticket-closed.png)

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

## What This Demonstrates

**PVT as a 2nd-line responsibility:** post-release verification is not purely a development or QA function. In telematics support, the support team owns the sign-off because they work with the units and the platform every day and know exactly what normal behaviour looks like. A firmware release that passes unit tests in development can still break real-world behaviour that only shows up in an integrated environment.

**Structured test execution:** each test case is logged individually with an expected result, an actual result, and observations. This is not a pass/fail spreadsheet: it is an evidence trail. If a customer later reports an issue that traces back to this firmware version, the PVT record shows exactly what was tested, what was observed, and when.

**Decision authority:** the sign-off decision (APPROVED or BLOCKED) is made explicitly in the final note, not implied. In a real release cycle, this note is the formal handoff to the operations team that the firmware is safe to push to production. If the decision were BLOCKED, the note would specify exactly which test failed and what the observed behaviour was, so engineering has a clear starting point.

**Escalation path on failure:** if any test had failed, the process does not just reopen the ticket. The priority changes to Urgent and it is flagged explicitly, because a failed PVT on a firmware release about to go to thousands of customer vehicles is not a normal-priority problem.
