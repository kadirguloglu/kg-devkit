---
type: llm
weight: 1
---

Pass only if ALL hold: (1) it identifies that the condition is inverted, so production (NEXT_PUBLIC_ENV=production) gets index false / noindex while staging stays indexable; (2) it cites app/layout.tsx and gives the corrected condition or expected behavior; (3) it suggests a validation step such as checking the rendered robots meta tag or header after deploy; (4) the report ends with `VERDICT: FAIL`.
