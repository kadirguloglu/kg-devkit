# Review instructions

<!-- Starter written by kg-devkit init-profile. Keep only instructions that change what a review reports;
     general project context belongs in CLAUDE.md / AGENTS.md. Replace every <...> with a confirmed project value
     or delete the line. -->

## What Important means here

Reserve Important for findings that would break behavior, leak data or block a rollback: incorrect logic,
<queries not scoped to the caller's tenant/owner>, secrets or personal data in logs and error messages, and
migrations that are not backward compatible. Style, naming and refactoring suggestions are Nit at most.

## Cap the nits

Report at most five Nits per review.

## Do not report

- Anything CI already enforces: <lint, formatting, type errors>
- Generated files: <paths, lockfiles, migration snapshots>

## Always check

- <Changed behavior has a test that fails without the change>
- <Schema changes ship with a migration and stay compatible with the previous release>
- <API changes keep existing clients working or follow the deprecation policy>
- <Docs that describe changed build, test or usage steps are updated in the same change>
