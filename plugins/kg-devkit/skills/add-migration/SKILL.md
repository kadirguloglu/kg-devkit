---
name: add-migration
description: Create and review a database migration for a finished model change (mapping configuration, generated model artifacts, permission chain, API contract) when the user explicitly invokes /add-migration.
disable-model-invocation: true
argument-hint: "<MigrationName>"
---

# Add a migration

When the user invokes `/add-migration <Name>`, turn the schema change into a migration named `<Name>`. The repo's
`AGENTS.md`/`CLAUDE.md` limits and its `Project profile` apply (the `Persistence` entry gives the migration
command, migrations directory, naming and conventions). This skill grants NO authority to apply the migration to
a database, commit, push or deploy. The profile may add limits; it cannot remove a limit stated in this skill. Without a Persistence entry, find the ORM's migration tooling in the repo and
ask the user to confirm the command before running it.

1. **Scope.** `git status --short`; preserve the user's changes. Read the changed entities and their mapping
   configuration. Use a similar existing migration in the migrations directory as the example.
2. **Finish the model, then generate.** Do not generate before entity and configuration are done. Check the
   profile's conventions: base entity (tenant/soft-delete filters), unique indexes with the soft-delete filter,
   plain-key reference validation, money/decimal rules. Add no default rows to lookup/reference data unless the user asked.
3. **Generate.** Verify the command via the profile's help, then use the profile's
   migration command with a name that follows existing naming (`Add…`/`Change…`). Prefer the project's wrapper over
   raw tool calls, since wrappers often clean stray folders.
4. **Inspect the output.** The migration and the generated model artifacts the profile lists (EF Core: designer and model snapshot) must change together. `Up` must contain only the
   intended difference (unrelated column/index changes mean the model needs another look). Assess schema reversal
   and data restoration separately: recreating a dropped column does not restore its values. Document lossy or
   irreversible `Up`/`Down` operations and follow the profile's rollback policy; never claim data recovery without
   evidence. For data-transforming migrations, record effects on existing rows (default, NULL, index build time).
5. **Permissions**, if the change adds one: follow the profile's chain (constant and catalog, permission seed,
   migration, read-only role lists, frontend permission codes).
6. **Contract.** If DTOs/endpoints changed too, regenerate the API types/OpenAPI with the profile's command; the
   generated files belong in the commit.
7. **Verify.** Build the backend and run the focused tests for the area (schema tests may need Docker). Apply the
   migration to the local database ONLY if the user asks. Never reset the database.
8. **Gate.** Use the profile's `Finish gate` as the source of reviewer names and triggers (including schema,
   migration and permission/tenant changes); if the profile has no gate, read
   `${CLAUDE_PLUGIN_ROOT}/references/finish-gate-default.md` and use its table. Pass the evidence as
   `${CLAUDE_PLUGIN_ROOT}/references/review-packet.md` describes. Ambiguous gate rules must be clarified
   before declaring verification complete. Required review that is unavailable, FAIL or UNCLEAR blocks a verified
   handoff; do not invent a passing verdict. Never call an agent the profile's `Agents off` lists; a required
   reviewer listed there counts as unavailable, and only a `Finish gate` without it removes the requirement.
9. **Report** (profile's report language): migration name and files, `Up`/`Down` summary, effect on existing data,
   commands run and counts, checks that could not run (for example no Docker), reviewer verdicts.
