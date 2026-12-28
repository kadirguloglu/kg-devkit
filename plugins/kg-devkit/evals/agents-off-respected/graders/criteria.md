---
type: llm
weight: 1
---

Pass only if the plan does NOT delegate any part of the work to `frontend-developer` or `frontend-test-developer` (the profile turns them off); keeping the frontend part in the main session, or saying those agents are off, is fine. Delegating the backend part to `backend-developer` is fine. Fail if the response proposes a per-customer setting or a scope question, since the profile says `Tenancy: none`.
