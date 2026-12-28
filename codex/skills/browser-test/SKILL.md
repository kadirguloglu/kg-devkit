---
name: browser-test
description: Test only the new or changed frontend behavior in Chrome, when the user explicitly asks for a browser check of the current diff or a commit range.
---

# Browser test of a change

In the running dev app, use Chrome to test only the frontend changes that were just made.
Scope, environment, data and report rules live in the `frontend-browser-tester` agent definition.
Take the commit range, file or focus note from the user's invocation as the target; do not rely on
`$ARGUMENTS` expansion or Claude fork metadata.
Call the `frontend-browser-tester` role through the available sub-agent tool, passing the target and limits in the task text.
If the sub-agent tool/role is unavailable, read the definition and do the same check in the main session, and report that limitation.

An empty target means the default target defined in the agent's scope rules (working tree, else the last commit).

If the profile's `Agents off` lists `frontend-browser-tester`, do not test: say that browser checks are turned off in
this repo and that removing the agent from `Agents off` turns them back on.

Do not change code or commit/push; report any defect with repro steps. The profile may add limits; it cannot remove a limit stated in this skill.
