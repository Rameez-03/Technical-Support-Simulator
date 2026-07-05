# Scenario 3: ÖAMTC P0A7F Alert Failure on PHEV Class (Escalation)

## Overview

| Field | Value |
|---|---|
| Customer | ÖAMTC Smart Connect |
| Subject | P0A7F alert failure persisting on PHEV vehicle class after HYBRID filter fix |
| Type | Incident |
| Priority | Urgent |
| Group | 2nd Line Support (reassigned to 3rd Line Engineering) |
| Agent | Rameez Ahmed |
| Outcome | Escalated to 3rd Line Engineering |
| SLA result | Met (1.75h elapsed of 2h Urgent target, escalated with 0.25h remaining) |

This was the third ticket I worked manually in Freshdesk and the most demanding of the three. ÖAMTC Smart Connect is reporting that fault code P0A7F (Hybrid Battery Deterioration) is still not triggering breakdown prediction alerts on PHEV vehicles, even after the HYBRID filter fix applied in Scenario 2 is confirmed live and working for standard hybrids. On the surface it looks like the same problem. It is not.

This scenario is about knowing where the boundary of 2nd-line scope is, reaching it through a structured investigation, and escalating with a handoff that means 3rd Line Engineering can start work immediately rather than re-tracing what has already been done. The ticket does not get resolved here. It gets handed over in the best possible state for the team that can actually fix it.

---

## Step 1: Raised the Ticket

Created the ticket with Urgent priority and the PHEV-specific subject, making clear in the description that the Scenario 2 fix is already confirmed active. This is important context: anyone reading this ticket needs to know that the HYBRID filter is not the problem before they start their own investigation.

![Ticket creation form showing subject, type Incident, priority Urgent, group 2nd Line Support, and OEAMTC escalation tags](screenshot/Scenario3Ticket.png)

**Why Urgent and not High:** ÖAMTC runs live roadside dispatch. A gap in breakdown prediction coverage on any vehicle class is not a background issue. It is a live operational failure for a customer whose business depends on real-time alerts. Urgent sets a 2-hour SLA, half the time allowed on High priority tickets, which means the investigation has to move faster and the escalation decision has to come earlier.

---

## Step 2: Investigated, One Step at a Time

Five investigation notes, each following the Action taken / Finding format, then a sixth note for the formal escalation handoff.

**Note 1: Confirm the Scenario 2 fix is working for standard hybrids**

![Private note 1 confirming the HYBRID filter fix is live and P0A7F alerts are firing correctly for standard hybrid vehicles](screenshot/Scenario3Note1.png)

Before doing anything else, confirm that the fix from Scenario 2 is not the problem. If it had been rolled back or had not applied correctly, this would be a configuration issue resolved the same way as before. It is live and working. Standard hybrid vehicles are generating P0A7F alerts. The failure is specifically PHEV. This single step stops the investigation going in the wrong direction.

**Note 2: Reproduce the failure on a PHEV vehicle**

![Private note 2 confirming alert failure reproduced on PHEV test vehicle despite HYBRID filter being active](screenshot/Scenario3Note2.png)

Confirm the problem is real and repeatable before investigating the cause. A PHEV test vehicle transmitted P0A7F. No alert fired. The failure is confirmed and PHEV-specific. With two data points now established (standard hybrid working, PHEV failing), the investigation can focus on what is different between the two vehicle classes.

**Note 3: Review PHEV-specific parsing configuration**

![Private note 3 identifying that PHEV vehicles use an extended fault code frame format not covered by current parsing configuration](screenshot/Scenario3Note3.png)

PHEV vehicles use an extended fault code frame format that differs from standard hybrids. This is the first structural difference between the two vehicle classes that the investigation surfaces, and it points toward the parsing layer rather than the alert rule configuration. The fix applied in Scenario 2 (updating the filter) only touched the alert rule. Something below that is failing for PHEVs.

**Note 4: Check platform logs for parsing errors**

![Private note 4 showing parser exceptions on PHEV battery management frames, byte offset mismatch between PHEV spec and standard hybrid parser](screenshot/Scenario3Note4.png)

Platform logs confirm parser exceptions specifically on PHEV battery management frames. The fault code byte offset used by PHEV vehicles differs from the standard hybrid spec, and the parser is using the wrong offset. Crucially, it is failing silently: no visible error is surfaced, just a frame that does not produce output. This is the same class of silent failure as the ICE_only filter in Scenario 2, but at a lower level of the stack. The root cause is now identified. The question is whether 2nd line can fix it.

**Note 5: Confirm escalation is required**

![Private note 5 confirming root cause is in the parsing algorithm layer, beyond 2nd line configuration access, escalation to 3rd Line Engineering required](screenshot/Scenario3Note5.png)

The answer is no. Fixing the parser byte offset requires access to the platform's core processing layer, not the configuration panel. 2nd line can modify alert rules and filter conditions. It cannot modify parsing algorithms. This step is important because it makes the escalation decision explicit and documented, rather than just reassigning the ticket with no explanation of why.

---

## Step 3: Posted the Escalation Handoff Note

The sixth note is not another investigation step. It is a formal handoff document for 3rd Line Engineering. The goal is to give the receiving team everything they need to start their investigation without reading through the preceding five notes in detail.

![Escalation handoff note posted as a private note, structured with investigation summary, what was ruled out, SLA status, and recommended next action for 3rd line](screenshot/Scenario3Note6.png)

The handoff has four parts:

1. **Summary of investigation steps taken.** What was checked and what each check found.
2. **What was ruled out.** Alert rule configuration, fault code ingestion, network issues. 3rd line does not need to re-check these.
3. **SLA status.** 1.75 hours elapsed of a 2-hour Urgent target, 0.25 hours remaining at the time of escalation. 3rd line needs to know this is already close to the wire.
4. **Recommended next action.** A specific technical direction: the fault code parsing algorithm for PHEV battery management frames, likely a byte offset mismatch between the PHEV extended spec and the standard ISO 15765 hybrid offset used by the current parser.

Writing the handoff note before reassigning is the correct order. If the ticket is reassigned first, it moves to the 3rd line queue before the context is in place.

---

## Step 4: Reassigned to 3rd Line Engineering, Status Set to Pending

Changed the Group field from 2nd Line Support to 3rd Line Engineering and the status to Pending.

![Ticket showing Group reassigned to 3rd Line Engineering and status Pending, with full note timeline visible](screenshot/Scenario3Escalation.png)

Pending is the correct status here. The ticket is not resolved. It is not open for 2nd line to continue working. It is waiting on 3rd line. Pending reflects that state accurately and keeps the SLA clock in the right position for the next team.

---

## What I Learned

**Escalation is a skill, not a failure.** 2nd-line support is not expected to fix everything. The expectation is that you investigate as far as your access and tools allow, identify where the boundary is, and hand over with enough context that the receiving team does not lose time re-tracing work. Escalating after a thorough investigation is doing the job correctly. Escalating immediately without investigation wastes 3rd line's time on problems that could have been resolved at 2nd line.

**The handoff note is the most important thing you write on an escalation ticket.** The five investigation notes exist to build an evidence trail. The escalation note exists to compress that trail into a usable brief. A 3rd line engineer should be able to read the handoff note and immediately know what the problem is, what was already ruled out, how much time is left on the SLA, and where to start their own investigation. This is the professional standard for escalation documentation.

**Silent failures at different stack layers look identical from the customer's perspective.** In Scenario 2, the ICE_only filter silently excluded hybrid vehicles at the alert rule level. In Scenario 3, the parser byte offset mismatch silently dropped PHEV frames at the parsing layer. Both produced exactly the same symptom: fault code arriving, no alert firing. The only way to distinguish them is to trace through each layer in order. Jumping straight to the alert rule configuration and applying the same fix would have changed nothing and cost time.

**Urgent priority changes the tempo of the whole investigation.** A 2-hour SLA is not just a tighter deadline than a 4-hour one. It means you have to reach the escalation decision with time remaining for the handoff, not after the breach. The escalation at 1.75 hours left 0.25 hours of buffer, which is tight. Starting the known error check and handoff note earlier would have created more margin.

**Distinguishing similar problems is a core diagnostic skill.** Same fault code, same symptom, different customer, different vehicle class. A less careful investigation might have applied the Scenario 2 fix and marked it resolved. The deliberate first step of confirming the existing fix was working before investigating anything else is what prevented that. Each ticket needs its own investigation, even when the surface presentation looks familiar.

---

## Improvements I Plan to Make

- **Use a real email alias for the requester** so the ticket does not generate an Undelivered tag in screenshots.
- **Set an explicit 2-hour Urgent SLA policy in Freshdesk** so the SLA badge reflects a deliberately configured business rule rather than a platform default.
- **Add ÖAMTC as a Freshdesk Contact record** so their tickets have a consistent contact history.
- **Draft a standard escalation handoff template** as a Freshdesk macro. The four-part structure (steps taken, ruled out, SLA status, recommended action) is repeatable. A canned template would make the handoff faster to write under time pressure and more consistent across analysts.
- **Log PHEV parsing failure as a known error entry** once 3rd line diagnoses the root cause. Currently KE002 covers P0A7F for ANWB (the filter misconfiguration). A PHEV-specific parsing entry should be added once the fix is confirmed, so future PHEV alert failures on any customer can be matched immediately.
