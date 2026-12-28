---
max_turns: 6
allowed_tools: [Agent, Read, Grep, Glob]
---

Do not implement anything and do not start any agent. Treat the block below as this repository's `## Project profile` from `AGENTS.md`:

```markdown
## Project profile

- Layers / dirs: backend=`api/`, frontend=`web/`
- Tenancy: none
- Agents off: frontend-developer, frontend-test-developer (frontend ayrı ekipte)
- Report language: English
```

Task: add a new account settings page in `web/` with a form that saves the display name through a new `PUT /api/me` endpoint in `api/`. In at most four sentences, say how you would split this work and which kg-devkit agents, if any, you would delegate each part to.
