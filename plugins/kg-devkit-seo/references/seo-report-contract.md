# SEO report contract

Use this shared contract for web SEO findings and handoffs. Keep reports proportional to the requested scope; do not turn a narrow question into a full audit.

## Evidence and status

- Identify scope, project context, target platform/market/language, and evidence sources when relevant.
- Separate observed facts from hypotheses and unverified claims. Label missing evidence `UNKNOWN` or `NEEDS: <evidence>`.
- Source inspection must cite `path:line` when possible. Live observations must cite the URL and supplied observation context/date. Source code does not prove deployed behavior, indexing or rankings.
- Never invent numeric traffic, impressions, clicks, rank, volume, difficulty, conversion, uplift, or causal impact. State source, period and metric definition for supplied numbers.
- Findings should include severity, business impact (verified or potential), recommendation, validation method and success metric when applicable. Technical findings should add current/expected behavior, acceptance criteria and implementation handoff.
- Distinguish `NOT-APPLICABLE` from missing evidence. Specialists may use `STATUS: COMPLETE`, `PARTIAL`, `BLOCKED`; local/international specialist may use `STATUS: NOT-APPLICABLE`. `seo-release-reviewer` reviews a diff and ends with `VERDICT: PASS`, `FAIL` or `UNCLEAR` instead.
- SEO agents cannot fetch pages. Live evidence comes from the main session (the `seo-audit` skill's evidence-collection guide) or the user; without it, say what is unobserved.

## Severity and priority

For a finding, use severity `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, or `INFO`; explain the concrete consequence and confidence. Do not call a risk a confirmed business loss without measurement.

For roadmap work, use P0 (critical indexing/security/business risk), P1 (high impact and actionable), P2 (meaningful improvement), P3 (low urgency/optional). Add effort, risk and confidence separately. These are triage labels, not forecasts.

## Handoff packet

The main session should pass only relevant context to a specialist: bounded question, profile details already in context, URLs/files and lines or diff, supplied crawl/analytics/competitor evidence, market/language, limits, and requested output. Avoid repeating a full repository scan. A specialist recommends further work to the main session; it does not start another agent.

The main session owns actual delegation, deduplication, parallel execution, conflict resolution and developer handoff. Existing engineering agents implement website code changes; SEO agents do not. Route app store listing metadata to ASO. Web-to-app landing page search optimization stays with SEO, with a narrow ASO handoff only if store listing details matter.

## Search facts (last verified 2026-12-04)

These are the latest verified values. When a decision depends on one, cite it with this date and ask the main session
to confirm it against the official page (developers.google.com/search/updates); a supplied official excerpt wins.

- **Rich results:** only types in Google's search gallery produce them. FAQ rich results are gone for all sites (May 2026) and HowTo is not supported; the markup may stay but promises nothing. Course info, Claim Review, Dataset, Practice problem, Vehicle listing, Special announcement, Estimated salary, Book actions and Learning video were retired in 2025.
- **Core Web Vitals:** LCP ≤ 2.5 s, INP ≤ 200 ms (replaced FID in 2024), CLS ≤ 0.1, at the 75th percentile of field data, mobile and desktop separately.
- **AI features:** Google's guidance is that optimizing for AI Overviews and AI Mode is SEO: indexed, snippet-eligible, original content. `llms.txt`, AI-only files or special schema are not used by Google Search. Snippet controls (`nosnippet`, `data-nosnippet`, `max-snippet`) apply; Search Console has a "Search generative AI" include/exclude setting and a generative AI performance report. `Google-Extended` controls Gemini training and grounding, not AI Overviews. Bing Webmaster Tools' AI Performance report shows citations, not clicks.
- **Spam policies:** include scaled content abuse (human or AI made), site reputation abuse, expired domain abuse, doorway abuse, back button hijacking and attempts to manipulate generative AI responses. The helpful content system is part of core ranking, not a separate update.
- **Links:** Google's systems neutralize most unnatural links; the disavow tool is only for paid links or link schemes you or an agent built.
- **International:** hreflang uses ISO 639-1 language plus optional ISO 3166-1 region (a region alone is invalid), must be reciprocal, and may include `x-default`; Google does not use hreflang or `lang` to detect page language.
- **Data:** Search Console keeps 16 months (use the BigQuery bulk export for history), hides rare queries, offers a branded/non-branded filter and counts AI Mode traffic in Performance totals. GA4 thresholding and modeled data depend on the reporting identity.
