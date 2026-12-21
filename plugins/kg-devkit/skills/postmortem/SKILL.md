---
name: postmortem
description: Draft a blameless postmortem document for a production incident or rollback when the user invokes /postmortem - builds the timeline, impact, root cause and action items from evidence only; read-only against live systems.
disable-model-invocation: true
argument-hint: "[incident title or date]"
---

# Incident postmortem (`/postmortem [title or date]`)

`/postmortem` writes one document about an incident that is already mitigated. If impact is still ongoing, say so
and stop: mitigation comes first (the `live-check` and `rollback` skills), the postmortem after. The repo's
`AGENTS.md`/`CLAUDE.md` limits and its `Project profile` apply: `Production` supplies workloads, health URLs,
runbook and, when present, the postmortem directory; `Observability` names where logs and metrics live. This skill
changes nothing in a live system, runs no deploy, rollback, migration or data command, reads no secret values or
business data, and never commits or pushes. The profile may add limits; it cannot remove a limit stated in this skill.

1. **Scope.** Establish with the user: what was observed, when it started and ended (with time zone), and what
   triggered this postmortem (user-visible outage, data loss, rollback or other manual intervention, slow
   detection). One incident per document.
2. **Evidence.** Collect what already exists, in this order: reports from this conversation (`live-check`,
   `rollback`, reviewer or browser-test reports), repo history for the window (`git log` with dates, release tags,
   changelog, migrations), the runbook, and anything the user pastes or points to (alerts, logs, chat, tickets).
   Ask the user for missing evidence instead of querying the live system yourself; if the user wants fresh
   read-only state, that is the `live-check` skill's job and its rules apply. Record the source of every fact.
3. **Timeline.** Order the events with their sources: change deployed, first symptom, detection, decisions,
   mitigation steps, recovery, verification. Keep observed times apart from estimated ones.
4. **Impact.** Who was affected, for how long, and whether data was lost, corrupted or exposed. A number needs a
   source; write `UNKNOWN` instead of estimating. If personal data may have been exposed, say that legal or
   compliance notification is a decision for the user's organization and outside this document's authority.
5. **Cause.** State the failure mechanism and tie it to evidence (commit, config, migration, dependency), then the
   contributing factors that let it reach users: a missing test, a review that was not triggered, a missing alert,
   an unclear runbook step. Mark each statement `CONFIRMED` or `HYPOTHESIS`; never present a hypothesis as the
   cause. Describe systems, conditions and decisions, not people: no blame, and roles instead of names unless the
   user asks for names.
6. **Actions.** Propose few, specific, verifiable actions, each typed prevent / detect / mitigate / process, each
   traceable to a cause or factor above. Owner and due date come from the user; write `UNASSIGNED` / `UNSET`
   otherwise. Where an action maps to this kit, name it (a `Finish gate` entry, a reviewer, a test, a runbook or
   profile field) but do not make the change here.
7. **Write.** Fill `${CLAUDE_PLUGIN_ROOT}/references/postmortem-template.md`, or the project's own template when
   the profile or runbook names one. Show the draft and get the user's approval, then save it in the profile's
   postmortem directory (ask for the path if the profile has none; suggest `docs/postmortems/`) as
   `<YYYY-MM-DD>-<short-slug>.md`. No secrets, tokens, customer data or internal hostnames the user wants kept out.
8. **Report** (profile's report language): the file path, what is confirmed, what is still hypothesis or unknown,
   the evidence that was missing, and the action items that need an owner.
