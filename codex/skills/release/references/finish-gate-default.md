# Default finish gate

Used by `release`, `verify-change` and `add-migration` **only when the Project profile has no `Finish gate` entry**.
A profile gate always wins; this table never adds a reviewer to a profile that defines its own gate.
Evaluate the triggers on the changed paths and the diff, not on the task description.

| Change in the diff | Required reviewer | Evidence to pass |
| --- | --- | --- |
| Migration files, entity/mapping configuration, raw SQL, query filters, index changes | `database-reviewer` | diff, migration output, focused test output |
| Authentication, authorization, permission lists, tenant/owner filters, file upload/download, cookies/CORS/CSRF, code that builds SQL/shell/HTML from input | `tenant-security-reviewer` | diff, tests for forbidden/foreign access |
| Endpoint routes, DTOs, enums, status/error codes, generated API types | `api-contract-reviewer` | diff, regenerated schema/types diff |
| Manifests or lockfiles of any package manager, CI action or base-image versions | `dependency-supply-chain-reviewer` | diff, audit command output if the profile names one |
| Nothing above | none (do not call reviewers "to be safe") | n/a |

`Tenancy: none` keeps the `tenant-security-reviewer` row: the reviewer then checks plain authorization, ownership and
input handling.

`performance-reviewer`, `observability-reviewer`, `accessibility-reviewer` and `correctness-reviewer` are advisory: call them only when the profile's gate names them
or the user asks. The same holds for reviewers of the optional plugins (`kg-devkit-seo:seo-release-reviewer` for
robots/noindex/canonical/hreflang/sitemap/redirect changes, `kg-devkit-aso:aso-release-reviewer` for store listings):
this table never requires them, because the plugin may not be installed.

Rules for every gate, profile-defined or default:
1. Prepare the evidence once as `review-packet.md` (next to this file) describes, then launch all triggered reviewers
   in the same turn: they are read-only and independent. Never run the same reviewer twice on an unchanged diff.
2. A required reviewer that is unavailable, returns `VERDICT: FAIL` or `VERDICT: UNCLEAR`, or returns no `VERDICT:`
   line blocks the commit or handoff. Report it as blocked; never infer a pass.
3. After fixing findings, re-run only the reviewers whose trigger paths changed again.
4. Never call an agent the profile's `Agents off` lists. Listing a reviewer there does not remove it from the gate:
   a required reviewer that is listed is unavailable (rule 2), so report the change as blocked and tell the user that
   only a profile `Finish gate` without that reviewer, or taking it off `Agents off`, clears the block.
