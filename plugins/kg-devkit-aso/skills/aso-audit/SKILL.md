---
name: aso-audit
description: Coordinates a scoped App Store / Google Play listing audit or refresh by selecting only the needed ASO specialists in the right order (search before copy, copy and creative in parallel, release review last) and consolidating a prioritized backlog. Use for multi-area ASO work, not a single copy draft or one experiment readout.
---

# Scoped ASO audit or listing refresh

Use this workflow in the main session. The main session is the only layer that delegates work; specialist agents never
spawn other agents. Read `## Project profile` from `AGENTS.md`/`CLAUDE.md` if it is not already in context, and use its
optional `ASO` section. Follow `Report language`; otherwise use the user's language. Missing optional ASO fields do not
block work.

1. Bound the request: app, platforms, countries, languages, audience, the decision to make and the evidence on hand.
   Classify the problem as discovery/visibility, listing conversion or first in-app activation, as
   `${CLAUDE_PLUGIN_ROOT}/references/aso-report-contract.md` defines the funnel.
2. If the current listing or competitor listings matter and were not supplied, collect them once as
   `${CLAUDE_PLUGIN_ROOT}/references/aso-evidence-collection.md` describes and record what could not be collected.
3. Select only the needed specialists and run them in dependency order:
   - `aso-search-specialist` first when keyword or field placement is in scope; its term map feeds the copy draft.
   - Then `aso-copy-localization-specialist` and `aso-creative-specialist` in parallel (one turn), each with the
     verified benefits, the search findings and the collected listing evidence.
   - `aso-growth-analyst` in parallel with any of the above when baselines, funnel diagnosis or an experiment plan is
     in scope; it needs dated counts, not listing text.
   - `aso-release-reviewer` last, once drafts or a diff and changed assets exist, with the draft text, assets, claim
     evidence and the analyst's experiment plan if one was made. Its `VERDICT: FAIL` or `VERDICT: UNCLEAR` blocks
     publication advice; fix inside the drafts and re-run only the reviewer.
   Do not run the whole team for a narrow question; a single deliverable goes straight to its specialist.
   Never call a specialist the profile's `Agents off` lists; name it in the report as skipped and the part of the
   audit left uncovered (a listed `aso-release-reviewer` means no publication advice).
4. Give each specialist the same relevant profile context and a bounded packet: question, platform, country and
   language, evidence file paths, limits and requested output. Do not make them repeat collection already done.
5. Consolidate duplicates and conflicts against evidence, by platform and market. Mark observations, hypotheses and
   unverified points separately. Never invent search volume, rank, conversion or experiment results. Ad spend is the
   user's decision: say whether it addresses the diagnosed funnel step, never plan the spend.

ASO audits are read-only: do not change App Store Connect or Google Play Console, publish a listing, start an
experiment, buy ads or contact users. Writing approved copy into repository metadata files (for example fastlane
`metadata/`) is an ordinary code change the user asks for separately. The profile may add limits but does not grant
these permissions.

Return scope and funnel diagnosis, selected specialists and why, evidence (with collection dates and gaps), consolidated
findings, copyable drafts with counts if made, the release reviewer's verdict if run, a prioritized backlog with success
measures, and open questions.
