# Scenario 1: AA Telematics Unit Offline

## Overview

| Field | Value |
|---|---|
| Ticket | #9 |
| Customer | AA Smart Breakdown |
| Subject | Telematics unit offline, no data transmission for 6 hours |
| Type | Incident |
| Priority | High |
| Group | 2nd Line Support |
| Agent | Rameez Ahmed |
| Outcome | Resolved at 2nd line, then Closed |
| SLA result | Resolved on time (Freshdesk's own SLA tracking) |

This was the first ticket I worked manually end to end in Freshdesk, rather than letting the automation script do it. The scenario: a vehicle telematics unit (TLM-AA-00482) belonging to the AA Smart Breakdown fleet stopped transmitting data for 6 hours, with no fault codes received. The goal was to triage it, investigate methodically, check it against a known errors database, resolve it, and close it, exactly as a 2nd-line analyst would.

---

## Environment Setup

Before working any ticket, the Freshdesk account needed two agent groups: **2nd Line Support** (where I sit) and **3rd Line Engineering** (the escalation target used in later scenarios).

![Freshdesk Admin Groups page showing 2nd Line Support and 3rd Line Engineering, with 1 active agent in 2nd Line Support](screenshot/groups.png)

![2nd Line Support group detail showing my agent account assigned as the only member](screenshot/2nd-line-group.png)

---

## Step 1: Raised the Ticket

Created a new ticket with subject, description, type, priority, group, and tags filled in manually.

![Ticket creation form with subject, type Incident, priority High, group 2nd Line Support, tags AA/hardware/unit-offline](screenshot/Scenario1Ticket.png)

**Why High priority:** a telematics unit going completely dark removes a vehicle from the Smart Breakdown alert pipeline. That is a direct gap in live roadside dispatch coverage, not a cosmetic issue, so it justified a 4-hour SLA target rather than a lower-priority queue.

---

## Step 2: Investigated, One Step at a Time

I added five private notes, each following an **Action taken / Finding** format, then a sixth note for the known error check. All six were posted within about three minutes of each other (02:54 to 02:57 AM in the ticket log), which is obviously much faster than a real investigation would take. The point of doing it manually wasn't to simulate real elapsed time but to practice the actual judgment calls and Freshdesk mechanics an analyst uses.

![Compose view for the first note, showing the Note button selected and the "Not visible to contact" lock confirming it is private](screenshot/Scenario1Note1.png)

![Full activity feed showing all 6 private notes with real timestamps, posted by Rameez Ahmed](screenshot/Scenario1Notes.png)

The five investigation notes, in order:

1. **Checked last known ping timestamp.** Confirmed the unit had been silent since 09:14, ruling out an intermittent connection and confirming a hard outage.
2. **Verified SIM card status.** Active, normal signal. This ruled out a network-layer cause early, before spending time on anything deeper.
3. **Checked firmware version and update status.** Found the unit was on v3.2.0 with an overnight update completed at 02:10, no update currently running. This was the step that actually pointed toward the cause: the unit went silent a few hours after an update completed, not during one.
4. **Issued a remote restart.** The unit acknowledged within 8 seconds, which confirmed it could still receive commands even though it was not transmitting, supporting a hung-process theory over a hardware failure.
5. **Confirmed transmission resumed.** Verified the fix actually worked rather than assuming it had, by checking that ping and location data were flowing again after the restart.

Then the known error check:

![Compose view for the known error check note, referencing KE001](screenshot/Scenario1KnownErrorCheck.png)

I cross-referenced the unit ID and symptom against the project's known errors file and found a match: **KE001, firmware process hang after overnight update**, with a documented workaround of a remote restart. That match confirmed the root cause and meant no new knowledge base entry was needed.

**Why this order matters:** each step is a deliberate elimination, network and SIM first because they are quick to check and rule out a whole category of cause, firmware state second because that is what actually produced a useful clue, and the fix only applied once a plausible cause was identified rather than as a first resort.

---

## Step 3: Posted the Public Resolution

Switched to **Reply** (not Note) to write the customer-facing explanation. This is a different register entirely from the private notes: no step numbers, no internal terminology like "known error check," just the outcome, the fix, and what to do if it happens again.

![Public reply compose view addressed to the AA fleet ops contact, summarising the root cause and fix](screenshot/Scenario1PublicReply.png)

---

## Step 4: Resolved and Closed

Changed status to Resolved, then Closed.

![Ticket list row for #9 showing tags, "Resolved a minute ago," "Resolved on time," priority High, group 2nd Line Support, status Resolved](screenshot/Scenario1Solved.png)

Note the **Undelivered** flag at the top left of that row. That is explained below.

---

## What I Learned

**Reply vs Note is a real access control, not just a label.** The lock icon and "Not visible to contact" text on every Note compose box made it obvious in practice, not just in theory, that private and public communication are enforced separately in the tool. Posting the wrong content to a Reply would genuinely leak internal reasoning to a customer.

**Freshdesk tracks SLA automatically.** The "Resolved on time" badge appeared without me calculating anything. Freshdesk has its own SLA policy engine tied to priority and business hours, and it timestamps every status change itself. This is a meaningful contrast to the automated part of this project, where the Python script has to calculate and report SLA manually because it is not actually waiting in real time between triage and resolution. In a real deployment, you would rely on Freshdesk's own SLA engine rather than reimplementing it.

**Email delivery is real, even in a trial.** When I sent the public Reply to a fictitious requester address (`fleetops@aa-smartbreakdown-test.com`), Freshdesk actually attempted SMTP delivery and the ticket got tagged **Undelivered** when it bounced. This was not a bug in my work, it is just what happens when you use a placeholder domain that does not exist. It was a useful reminder that a helpdesk tool is wired into real infrastructure, not a sandboxed form.

**Known error matching is a genuine judgment call when done manually.** The automated script in this project matches known errors by a strict unit ID substring check. Doing it by hand, I had to actually read the unit ID in the ticket, recognise it against the knowledge base entry, and decide it was a confident match. That is a small thing, but it is the actual skill the automation is standing in for.

**Investigation order is a deliberate efficiency decision, not just a checklist.** Checking SIM and network status before firmware state was not arbitrary. Cheaper, faster checks that can rule out whole categories of cause should come before slower, more specific ones. This is the same principle as triage: spend the least effort to eliminate the most possibilities first.

---

## Improvements I Plan to Make

- **Use a real email alias for requester contacts** (for example a plus-addressed Gmail address I control) instead of fictitious test domains, so future tickets deliver cleanly and the Undelivered flag does not appear in screenshots for scenarios where it is not the point being demonstrated.
- **Configure an explicit Freshdesk SLA policy** matching the 4-hour High priority target used in the scenario data, rather than relying on whatever Freshdesk's default trial policy applies. That would make "Resolved on time" reflect a deliberately configured business rule instead of a platform default.
- **Build a canned response (macro) for the resolution reply structure** and a private note template for the Action taken / Finding format. Typing both out fully by hand works for a one-off demo, but a real high-volume queue would use templates for the repeatable parts and reserve manual typing for the ticket-specific findings.
- **Add AA as a proper Freshdesk Contact record** rather than typing a raw requester email on each new ticket, so multiple tickets from the same customer link to a consistent contact history instead of being treated as unrelated one-offs.
- **Link related tickets explicitly** where a known error applies, using Freshdesk's related-ticket linking rather than only referencing the KE ID in free text, so the known error's ticket history becomes queryable rather than just mentioned in passing.
