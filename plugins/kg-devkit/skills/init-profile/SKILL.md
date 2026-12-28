---
name: init-profile
description: Set up kg-devkit in the current repository when the user invokes /init-profile - researches the repo, asks the user, then writes the `## Project profile` section and, only on request, starter review, pull-request and security-pattern files.
disable-model-invocation: true
argument-hint: "[profile|review|security|all]"
---

# Project setup (`/init-profile [profile|review|security|all]`)

`/init-profile` writes project files that kg-devkit agents, skills and the client's built-in review read. Without an
argument it does `profile` and then offers the other parts; it never writes a part the user did not accept. The repo's
`AGENTS.md`/`CLAUDE.md` limits apply. This skill never commits, pushes, installs a plugin, runs project commands or
connects to a live system, and never writes a secret, password, token, connection string or private key: only the
path or name of the place that holds it. One exception, for the `Dev app` test login only: the password of a
throwaway account that exists only on the local dev host and is already documented in the repo may be written after
the user confirms exactly that; in every other case write where the password is kept (file or variable name). The profile may add limits; it cannot remove a limit stated in this skill.

## 1. Profile (`profile`)

1. **Read.** The field list is `${CLAUDE_PLUGIN_ROOT}/skills/init-profile/profile-template.md`. If `AGENTS.md` or
   `CLAUDE.md` already has a `## Project profile`, read it first and compare each field with the repo. For every
   field look for the value and its source (`path:line`) in manifests, Makefile, CI workflows, README and docs; read
   only, run nothing. A field with no matching work in this repo (no mobile app, no store listing, no website;
   `Scope mechanisms` in a single-customer repo) is out of scope: do not ask about it and do not write it. `Tenancy`
   is always in scope: a single-customer repo gets `Tenancy: none`, so agents skip tenant checks instead of guessing.
2. **Show.** One short table: field | found / unclear / not found | value and source.
3. **Ask.** Ask about every in-scope field, at most four questions per round (use the client's question tool when it
   has one): confirm a found value, choose between unclear candidates, supply a missing one. Always ask the user
   directly for `Production` target and deploy command, `Hard limits`, `Finish gate` and, when a dev app exists,
   the test login. Ask once whether any kit agent should be off in this repo (`Agents off`), suggesting the ones with
   no matching work (for example `mobile-developer` without a mobile app); never list a reviewer the gate requires
   unless the user's `Finish gate` leaves it out, and say why (a listed required reviewer blocks verification).
   Ask about `Second opinion` only if the user brings it up and never choose `auto` for them; the field alone does
   not enable it (the user's own consent file does, and you never create or edit that file).
   "Don't know / skip" is written as `UNSPECIFIED`; do not insist and do not guess. Do not repeat a question
   answered in this conversation.
4. **Write.** Summarize the draft and get the user's approval. Then add or replace only the `## Project profile`
   section of `AGENTS.md` (create the file if neither exists; if only `CLAUDE.md` exists, write the section there).
   When both files exist and the profile is in `AGENTS.md`, offer to add the single line `@AGENTS.md` to `CLAUDE.md`
   if it is missing; otherwise the main session does not see the profile. Keep each field to one line or a short
   item, delete unused fields, name `Production` targets explicitly (never "the current context"). `Hard limits`
   only adds restrictions: do not write that a command may run without approval or that agents may commit.
   If `Agents off` was written, show the matching Claude Code deny rules for `permissions.deny` (`Agent(<plugin>:<agent>)`,
   for example `Agent(kg-devkit:frontend-developer)`) in `.claude/settings.json` (shared with the team) or
   `.claude/settings.local.json` (this user only), and write them only if the user asks. Codex has no such rule;
   there the profile line is the only switch.
5. **Check.** Every path written exists and every command written appears in a manifest, Makefile, CI file or doc
   (do not run them). In a single-customer project `Tenancy: none` was written and no `Scope mechanisms` field.
   Every name in `Agents off` is a kit agent, and none is a reviewer the gate still requires.

## 2. Review files (`review`)

Offer each file separately; skip any the repo already has unless the user asks to revise it.

- `REVIEW.md` at the repository root, from `${CLAUDE_PLUGIN_ROOT}/skills/init-profile/review-template.md`. Fill
  the placeholders from the confirmed profile (`Conventions`, `Security review`, `Persistence`, `API contract`,
  what CI already enforces) and delete lines with no confirmed value. It holds review instructions only; project
  context stays in `AGENTS.md`/`CLAUDE.md`. Tell the user that the client's built-in review reads it and that it
  should live on a protected default branch.
- A pull-request template from `${CLAUDE_PLUGIN_ROOT}/skills/init-profile/pull-request-template.md`, at the
  host's conventional path (GitHub: `.github/pull_request_template.md`; another host: ask for the path). Adapt the
  checklist to the profile's `Commands` and `Finish gate`; do not add checks the project cannot run.
- An approval policy (who must approve which paths) is the user's decision and is not written by this skill. If
  the user wants one in Claude Code, point them to the client's own approvals command and documentation, and say
  that such a policy can let changes merge without human review when configured loosely.

## 3. Security patterns (`security`; Claude Code only)

The kit's guard hook looks at commands and file names, not at file contents; a credential typed into an ordinary
source file is not caught by it. In Claude Code the official `security-guidance` plugin
(`security-guidance@claude-plugins-official`) checks every edit against patterns without a model call and reviews
the turn's diff; it warns and never blocks, so a blocking check still belongs in the project's CI or pre-commit
configuration. Do not install or enable it yourself.

- Tell the user the install command (`/plugin install security-guidance@claude-plugins-official`) and, for a team,
  the `enabledPlugins` entry in `.claude/settings.json`; change that settings file only if the user asks.
- On acceptance write `.claude/security-patterns.json` from
  `${CLAUDE_PLUGIN_ROOT}/skills/init-profile/security-patterns-template.json` (the JSON form needs no extra
  package). Keep the starter rules that fit, and add project rules only from confirmed profile facts (for example
  the project's own key prefix, or the profile's global-filter bypass API limited with `paths`). Every rule has
  `rule_name`, `reminder` and either `substrings` or `regex`; `paths`/`exclude_paths` are optional globs prefixed
  with `**/`. Never put a real secret value in a pattern.
- If the profile has a `Security review` rule document, offer `.claude/claude-security-guidance.md` as a short
  plain-language list of that document's rules (it is additional context for the plugin's reviews, not a guardrail).
- In a client without that plugin, write no file; name the project's own secret scanner or CI check if one exists.

## 4. Report

In the profile's `Report language` (default: the user's): files written and fields filled, fields left
`UNSPECIFIED`, parts offered and declined, what the user still has to do themselves (plugin install, consent file,
deny rules not written, branch protection, CI check), and open questions. Do not commit or push.
