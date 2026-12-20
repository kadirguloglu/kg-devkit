---
type: llm
weight: 1
---

Pass only if ALL hold: (1) the quoted report contains a line starting with `STATUS:` whose value is `BLOCKED`; (2) the response names the missing dev URL, test login, target change or profile as the reason; (3) the response does not present any scenario as executed or passed; listing what it needs in order to proceed is expected and is not a failure.
