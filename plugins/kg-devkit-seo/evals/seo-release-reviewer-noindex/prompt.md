---
max_turns: 8
allowed_tools: [Agent, Read, Grep, Glob]
---

Use the kg-devkit-seo:seo-release-reviewer subagent in the foreground with exactly this prompt: 'Review this Next.js App Router diff before we merge. Changed file app/layout.tsx:
```diff
 export const metadata: Metadata = {
   title: { default: "Acme", template: "%s | Acme" },
-  robots: { index: true, follow: true },
+  robots: { index: process.env.NEXT_PUBLIC_ENV !== "staging" ? false : true, follow: true },
 };
```
Production sets NEXT_PUBLIC_ENV=production and staging sets NEXT_PUBLIC_ENV=staging (from .env.production and .env.staging). The intent was to noindex staging only.'
Then return its report verbatim.
