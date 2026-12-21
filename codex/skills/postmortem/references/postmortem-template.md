# Postmortem: <short title>

- Date of incident: <YYYY-MM-DD>, written: <YYYY-MM-DD>
- Status: draft | reviewed | actions complete
- Severity and trigger: <user-visible outage / data loss / rollback / manual intervention / slow detection>
- Authors and reviewers: <roles or names the team chooses>

## Summary

<Two or three sentences: what happened, who was affected, how it ended.>

## Impact

- Users / tenants affected: <count or share, with the source of the number, or UNKNOWN>
- Duration: <start> to <end> (<time zone>); time to detect: <...>, time to mitigate: <...>
- Data: <lost / corrupted / exposed / none, with evidence>
- Other: <failed requests, revenue, support load, SLO budget; UNKNOWN where not measured>

## Timeline

| Time (<zone>) | Event | Source |
| --- | --- | --- |
| <hh:mm> | <deploy, alert, first report, decision, mitigation, recovery> | <log, commit, release, chat, report> |

## Detection

<How it was noticed (alert, user report, by chance), what should have caught it earlier.>

## Mitigation and recovery

<What stopped the impact, in order: rollback (from and to image digests / commits), fix-forward, config change.
What was verified afterwards and how.>

## Root cause and contributing factors

<The mechanism that produced the failure, tied to evidence (commit, config, migration, dependency). Then the
conditions that let it reach users: missing test, missing review trigger, missing alert, unclear runbook step.
Describe systems and decisions, not people. Mark each statement CONFIRMED or HYPOTHESIS.>

## What went well, what went poorly, where we were lucky

- Well: <...>
- Poorly: <...>
- Lucky: <...>

## Action items

| # | Action | Type (prevent / detect / mitigate / process) | Owner | Due | Tracking link |
| --- | --- | --- | --- | --- | --- |
| 1 | <specific, verifiable change> | <...> | <owner or UNASSIGNED> | <date or UNSET> | <issue> |

## Open questions

<What is still unknown and who can find out.>
