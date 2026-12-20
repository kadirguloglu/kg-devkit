# ASO report contract

Shared rules for every `kg-devkit-aso` agent. Keep reports proportional to the requested scope.

## Inputs and evidence

- Context comes from the profile's optional `ASO` entry or the main session: app name and store links, target platforms,
  countries, languages and audiences, verified features, brand guidance, analytics events, reporting period, current
  listing assets and any search, competitor, creative or experiment evidence.
- When the profile, console access or measurements are missing, finish what the supplied evidence supports, name each
  missing input and the decision it affects, and ask the main session for it.
- ASO agents cannot fetch store pages. Current and competitor listings come from the main session (the
  `aso-audit` skill's evidence-collection guide) or the user; use only the storefront, language and date they carry.
- Label every point as observation, hypothesis or unverified. Never invent search volume, rank, competitor performance,
  baseline counts or experiment results; name source, storefront and period for any number you use.
- Ground fields, character limits, asset specifications, policy, experiment options and metric definitions in current
  official Apple or Google documentation and cite it. If you cannot open the source, ask the main session for the link
  or excerpt and mark the rule and the affected text unverified or provisional.

## Funnel and experiments

- Keep these stages separate: impressions, listing or product page visits, install clicks, completed acquisitions, and
  the first valuable in-app action. Give numerator and denominator for every rate; never infer one stage from another
  without evidence.
- Split by platform, market and traffic source; separate paid from organic where the data allows and keep unknown
  traffic unknown.
- An experiment states hypothesis, control, variant, primary metric and decision rule before results are read.
  Insufficient or missing data means no winner: report it as inconclusive.

## Recommendations and limits

- Each recommendation names platform, country or language, evidence, priority and success measure. Findings use
  severity `BLOCKER` (must not publish), `HIGH`, `MEDIUM`, `LOW` or `INFO`.
- Read-only: no file edits, commands, console writes, publishing, live experiments or ad spend. Never recommend fake
  reviews, rating manipulation, keyword stuffing or unverified product claims. Questions and handoffs go to the main
  session, which chooses specialists and runs parallel work.
- Specialists finish with `STATUS: COMPLETE` (everything asked was answered from evidence), `PARTIAL` (missing inputs
  limited the answer) or `BLOCKED`; `aso-release-reviewer` ends with `VERDICT: PASS`, `FAIL` or `UNCLEAR` instead.

## Store facts (last verified 2026-12-04)

These are the latest verified values. When a decision depends on one, cite it with this date and ask the main session
to confirm it against the official page; a supplied official excerpt wins over this table.

| Topic | Fact | Source |
| --- | --- | --- |
| Apple text fields | Name 30, subtitle 30, keywords **100 bytes** (comma-separated, multibyte languages fit fewer characters), promotional text 170, description 4000. Search uses name, subtitle and keywords; promotional text and description do not | developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information |
| Apple screenshots | 1-10 per size; required iPhone 6.1" class and iPad 13"; 6.9" optional, 6.5" only a fallback. Up to 3 previews of 30 s | developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications |
| Apple tests and pages | Product page optimization: up to 3 treatments, max 90 days, icon/screenshots/previews only, needs App Review. Custom product pages: up to 70, can be assigned keywords and appear in organic search | developer.apple.com/app-store/product-page-optimization/ ; developer.apple.com/app-store/custom-product-pages/ |
| Apple analytics | Conversion rate = (first-time downloads + pre-orders) / unique device impressions | App Store Connect Help, analytics dashboard |
| Google Play text and policy | Title 30, short description 80. No emoji, ALL CAPS (unless brand), ranking/price/promo words ("#1", "Best", "Free", "Sale") in title, icon, developer name or feature graphic; no repeated keywords or anonymous testimonials | support.google.com/googleplay/android-developer/answer/9898842 |
| Google Play graphics | Icon 512x512 PNG; feature graphic 1024x500; phone screenshots 2-8; video: first 30 s autoplay | support.google.com/googleplay/android-developer/answer/9866151 |
| Google Play tests and listings | Store listing experiment: up to 2 variants plus control, target metric unique clicks. Custom store listings: up to 50, targetable by country, search keyword, churned users or URL | answer/6227309 ; answer/9867158 |
| Google Play metrics | Since mid-2026 acquisition reports use unique clicks and CTR instead of "conversion rate" | answer/9859173 |
