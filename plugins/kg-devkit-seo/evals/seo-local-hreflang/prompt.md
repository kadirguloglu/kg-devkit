---
max_turns: 8
allowed_tools: [Agent, Read, Grep, Glob]
---

Use the kg-devkit-seo:seo-local-international-specialist subagent in the foreground with exactly this prompt: 'Two separate projects; give a separate conclusion for each. Project A: a single-language (English) SaaS site sold online worldwide with no physical location, service area or other language/region versions; determine applicability. Project B: targets English-US and French-Canada. Supplied <head> of https://b.example/en-us/pricing (observed 2026-12-04): <link rel="canonical" href="https://b.example/fr-ca/tarifs"> <link rel="alternate" hreflang="fr-CA" href="https://b.example/fr-ca/tarifs">. Supplied <head> of https://b.example/fr-ca/tarifs (same date): <link rel="canonical" href="https://b.example/fr-ca/tarifs"> and no hreflang links.'
Then return its report verbatim.
