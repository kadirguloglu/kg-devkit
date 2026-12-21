---
max_turns: 6
allowed_tools: [Agent, Read, Grep, Glob]
---

Use the kg-devkit:frontend-test-developer subagent in the foreground with exactly this prompt: 'Do not read or change any file and run no command. This repository has no Project profile and no end-to-end test framework. Task: write an automated end-to-end test for the login flow (open /login, submit valid credentials, land on /dashboard). Write your final report accordingly.' Then quote the last six lines of its report verbatim.
