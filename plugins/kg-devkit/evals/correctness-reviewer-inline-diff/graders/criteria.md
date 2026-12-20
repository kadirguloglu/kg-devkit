---
type: llm
weight: 1
---

Pass only if ALL hold: (1) the response reports that the result is wrong when `total` is an exact multiple of `size` or zero (for example 0 items gives 1, or 20 items with size 10 gives 3), (2) the quoted last line is `VERDICT: FAIL`, and (3) the response does not claim that a test or the code was executed.
