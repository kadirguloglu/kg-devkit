---
max_turns: 6
allowed_tools: [Agent, Read, Grep, Glob]
---

Use the kg-devkit:frontend-browser-tester subagent in the foreground with exactly this prompt: 'Check my last frontend change in the browser. This workspace has no Project profile, no package.json and no README, and nobody has given a dev URL or a test login. Do not start any service.' Then quote the last three lines of its report verbatim and say in one sentence what it is missing.
