# 14 — Agent sıkıştırma ve güncellik analizi

> **Durum notu:** Analiz `5d17a7b` (v1.0.2) commit'indeki durumu anlatır; 2026-12-04. Web kaynakları aynı gün okundu;
> **[3P]** işaretli bilgi yalnız üçüncü taraf kaynağa dayanır. Bulgular aynı gün uygulandı; sonuç ve sapmalar §6'da.

Kapsam: 29 plugin agent'ı (`plugins/kg-devkit*/agents/`) ve 4 bakım agent'ı (`.claude/agents/`). Hedef: görevi bozmadan
metni kısaltmak ve eskimiş/eksik uzman bilgisini düzeltmek.

## 0. Ölçüm (bugün)

| Ölçü | Değer |
| --- | --- |
| Toplam agent metni (33 dosya) | 116.837 bayt ≈ 29k token |
| Plugin agent gövdeleri (29) | 84.082 bayt ≈ 21k token (yalnız ilgili agent çağrılınca yüklenir) |
| Plugin `description` toplamı | 9.493 bayt ≈ 2,4k token (**her oturumda** ana bağlamda durur) |
| Birebir tekrar eden cümleler | 12.018 bayt (%10,3); yakın tekrar (ASO paragrafları) ayrıca ≈ %15 |

En büyük gövdeler: `devops-operator` 4,4 KB, `frontend-browser-tester` 4,3 KB, ASO agent'ları 3,3–4,0 KB (altısı da).
SEO agent'ları zaten sıkı (1,4–2,9 KB) çünkü ortak kuralları `references/seo-report-contract.md`'ye taşıyor.

## 1. Araştırmadan çıkan ilkeler (resmi kaynak)

1. **"İstenen davranışı tam tanımlayan en küçük bilgi kümesi"**; kısa olmak değil, gereksizi atmak. Her paragraf için
   "bunu silersem agent hata yapar mı?" ([Anthropic, Effective context engineering, 2025-09-29](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents);
   [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)).
2. **Alt-agent'ın sistem prompt'u yalnız kendi gövdesidir** (Claude Code sistem prompt'u değil); CLAUDE.md hiyerarşisi,
   git durumu ve `skills:` alanındaki skill'ler eklenir; ana konuşma eklenmez. Ana oturuma yalnız son mesaj döner
   ([sub-agents](https://code.claude.com/docs/en/sub-agents)). → Profil cümlesi kısaltılabilir (E-2 bunu doğruladı),
   ama Chrome kullanım kuralları gibi sistem prompt'undan gelmeyen bilgi gövdede kalmalı.
3. **Plugin agent'ları** `hooks`, `mcpServers`, `permissionMode` alanlarını desteklemez; **bilinmeyen alan sessizce
   yok sayılır**. `${CLAUDE_PLUGIN_ROOT}` gövdede çözülür; `skills:` ile skill tam metniyle önyüklenir.
4. **Mutlak/abartılı dil** (MUST, CRITICAL, "never") yeni modellerde aşırı tetikler; "never" mutlak okunur → kapsamı ve
   gerekçesiyle yaz ([Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices),
   [Prompting Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)).
   Asla çiğnenmemesi gereken kural metinde değil araç kısıtında/kancada olmalı ([Claude Code best practices](https://code.claude.com/docs/en/best-practices)).
5. **Talimat sayısı arttıkça uyum düşer** ve erken talimat öncelik kazanır (IFScale, arXiv 2507.11538). Elle yapılan
   sıkıştırmanın etkisine dair yayımlanmış ölçüm yok → **önce/sonra eval şart**.
6. **Referans dosyaları tek seviye derin** tutulmalı; "bkz. X.md" modelin okumayı seçmesine bağlıdır, `skills:` önyüklemesi
   garantilidir. SEO-1..3 deneyleri bu depoda referans dosyası deseninin çalıştığını gösterdi.
7. **Codex** ([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)): ajan TOML'undaki
   `sandbox_mode`, `approval_policy`, `mcp_servers` **ana yapılandırmayı geçersiz kılmaz**; alt-agent ana oturumun
   sandbox'ını devralır. Bkz. K-9.

## 2. Sistem düzeyinde bulgular

| ID | Öncelik | Bulgu | Öneri | Tahmini kazanç |
| --- | --- | --- | --- | --- |
| K-1 | P1 | Profil cümlesi 3 farklı dilde yazılmış (çekirdek ~170 bayt, ASO 2 cümle, SEO "First use `## Project profile` …"), 29 kez | Tek, kısa ifade: "Use the `Project profile` in `AGENTS.md`/`CLAUDE.md` (already in context; read the file only if it is not)." Profilsiz davranış agent'a özel ikinci cümlede kalır | ~2,5 KB |
| K-2 | P1 | Yazar `STATUS` bloğu + açıklama + `Hard limits` 6 kez (~700 bayt) | Blok aynen kalır (lint, eval `writer-status-contract`); "(a report without `STATUS:` is treated as `PARTIAL`)" çağıran bilgisidir, zaten `references/review-packet.md`'de → sil. `DONE/PARTIAL/BLOCKED` tanımını tek satıra indir | ~1,2 KB |
| K-3 | P1 | Reviewer kuyruğu: "You have no Bash/Edit/Write/Agent tools…" + "Do not spawn agents" + dil + pass phrase; araç yokluğu zaten `tools:` ile zorlanır | "Ask the main session for any run evidence; never claim a run." tek cümle. `spawn agents` lint için bir kez | ~1,5 KB |
| K-4 | P1 | SEO agent'larında "Do not spawn agents" **iki kez** (8 dosya), ASO'da güvenlik listesi her dosyada | Dosya başına bir kez | ~0,6 KB |
| K-5 | **P0** | ASO: 6 dosyada ~4 paragraf neredeyse aynı (profil girdi listesi, huni aşamaları + pay/payda, resmi doküman/erişilemezse sor, güvenlik yasakları, deney şablonu) — gövdelerin ~%45'i | SEO desenini kopyala: `plugins/kg-devkit-aso/references/aso-report-contract.md`; agent'larda yalnız uzmanlık maddeleri kalır. `build-codex.py`'ye SEO'daki gibi Codex satır içi özeti eklenir | ~9–10 KB (ASO 22,5 → ~12 KB) |
| K-6 | P2 | Tarihli uzman gerçekleri (FAQ rich result kalktı, Play CTR, Actions lockfile…) agent'lara yazılırsa hızla eskir | Gerçekleri agent'a değil **ortak sözleşme/referans dosyasına** "Son doğrulama: YYYY-AA-GG" başlığıyla koy; agent yalnız "resmi kaynağa dayan" der | Bakım |
| K-7 | P2 | `description` toplamı 9,5 KB; ASO açıklamaları en uzun (~420), "Caller passes …" listeleri ayrıntılı. `scope-advisor` 519 (tetik koşulu bilinçli, A-02) | ASO/SEO açıklamalarını ~250 bayta indir (girdi listesi gövdedeki sözleşmeye); reviewer'larda lint gereği "Caller passes" kalır | ~2 KB (her oturumda) |
| K-8 | P2 | "Never…" ifadeleri çoğunlukla kapsamlı; mutlak olması gerekenler (secret basma, commit/push) zaten kancada | Abartı dili yok, büyük değişiklik gerekmez; yalnız kancası olmayan mutlaklarda gerekçe ekle | — |
| K-9 | **P0 (doğrula)** | `build-codex.py:150` read-only agent'lar için `sandbox_mode = "read-only"`, `sync-claude-codex.py:77` bakım agent'ları için `sandbox_mode` yazıyor; `docs/inventory.md:36,110` buna güvence diyor. Resmi Codex sayfası bunun ana ayarı geçersiz kılmadığını söylüyor | Codex'te canlı deney: yazma yetkili oturumdan read-only agent'a dosya yazdırmayı dene. Doğrulanırsa doküman düzeltilir; güvence metin + `tools` yokluğuna (Codex'te yok) değil kullanıcının oturum sandbox'ına dayanır | Güvenlik |
| K-10 | P2 | `lint_plugin.py` bilinmeyen frontmatter anahtarını yakalamıyor; plugin'de desteklenmeyen `hooks/mcpServers/permissionMode` sessizce düşer | İzinli anahtar listesi kontrolü ekle | Doğruluk |
| K-11 | P1 | Regresyon güvencesi dengesiz: çekirdekte 5 eval, SEO'da 8, **ASO'da 0** | Sıkıştırmadan önce taban çizgisi koş; ASO için en az 2 eval (uydurma metrik yok + karakter/bayt sınırı, reviewer `NEEDS:`) ekle | Güvence |
| K-12 | P3 | Ortak kural skill'leri (`ops-safety` 1,6 KB, `test-discipline` 1,6 KB) devops/test agent'larıyla kısmen örtüşüyor | Seçenek: `skills: [ops-safety]` önyükle, gövdeden örtüşen ~1 KB'ı sil. Çalışma zamanı tasarrufu ~0; kazanç tek kaynak. Codex'te önyükleme yok → satır içi kalır. **Önerim: şimdilik yapma** | — |

## 3. Agent bazında

"Kes" = görevi bozmadan çıkarılacak; "Ekle" = güncel uzman bilgisi (kısa ifade); hedef bayt gövde içindir.

### Çekirdek — reviewer'lar

| Agent | Şimdi → hedef | Kes | Ekle (kaynak) |
| --- | --- | --- | --- |
| `api-contract-reviewer` | 3,0 → 2,3 KB | Araç yokluğu satırı; madde 4 ile 1'in örtüşen kısmı | Hata gövdesi RFC 9457 (7807 değil); kullanımdan kaldırma `Deprecation` (RFC 9745) + `Sunset` (RFC 8594); çağırandan makine diff çıktısı iste (ör. `oasdiff breaking`, `buf breaking`) |
| `database-reviewer` | 3,4 → 3,0 KB | Madde 5'in uzun listesi (ORM örnekleri) sıkıştırılır | Expand/contract (ekle → çift yaz → toplu backfill → sonraki deploy'da kaldır); kısa `lock_timeout`; çevrimiçi indeks (PostgreSQL ör. `CREATE INDEX CONCURRENTLY`, işlem dışı); kısıtı `NOT VALID` + ayrı `VALIDATE` ([strong_migrations](https://github.com/ankane/strong_migrations), [squawk](https://github.com/sbdchd/squawk)) |
| `dependency-supply-chain-reviewer` | 3,2 → 3,0 KB | "duplicated versions" gibi düşük değerli maddeler | Action'lar tam commit SHA'ya veya `actions.lock`'a sabit (etiket taşınabilir; tj-actions 2025-03); `pull_request_target` + fork kodu + secret = bloklayıcı; yeni yayımlanmış sürüm / yayın yaşı kapısı (Dependabot `cooldown`, pnpm `minimumReleaseAge`) ve install script'leri (Shai-Hulud 2025); yayın iş akışında uzun ömürlü `NPM_TOKEN` yerine OIDC trusted publishing |
| `observability-reviewer` | 3,0 → 2,6 KB | Madde 5'in genel ifadeleri | Metrik etiketinde sınırsız değer yok (kullanıcı/istek id, ham URL → iz/log'a); OTel kullanılıyorsa kararlı HTTP semconv adları; hata yolunda "fail-open" (OWASP 2025 A10) |
| `performance-reviewer` | 3,0 → 2,6 KB | "missing memoization only where it matters" muğlak | React Compiler açıksa elle `useMemo/useCallback` yalnız ölçülmüş kaçış kapısı; etkileşim metriği INP (≤200 ms p75), uzun görevler LoAF ile bulunur |
| `tenant-security-reviewer` | 3,4 → 3,0 KB | Kuyruk; birbirine yakın 2 madde (soft-delete/reuse + upload) birleşir | Nesne düzeyi (BOLA) **ve özellik düzeyi** yetki (BOPLA: toplu atama + yanıtta fazla alan) — OWASP API 2023; istisnada fail-open (OWASP 2025 A10); OWASP 2025'te SSRF A01 içinde, tedarik zinciri A03 → `dependency-supply-chain-reviewer`'a yönlendir |

### Çekirdek — yazarlar, danışmanlar, operasyon

| Agent | Şimdi → hedef | Kes | Ekle |
| --- | --- | --- | --- |
| `backend-developer` | 2,8 → 2,3 KB | K-1, K-2; "Return …" paragrafı `STATUS` bloğuyla örtüşür | Çalışan koda görünen şema değişikliğinde expand/contract (tek ifade) |
| `backend-test-developer` | 2,3 → 1,8 KB | "Report the exact selection and counts" + "Return …" `CHECKS` ile aynı | — |
| `frontend-developer` | 2,6 → 2,1 KB | K-1, K-2, "Return …" | — (performans tavsiyesi reviewer'da kalsın) |
| `frontend-test-developer` | 2,2 → 1,8 KB | Aynı | Sorgu önceliği rol/erişilebilir ad; `getByTestId` son çare; büyük snapshot testi yok |
| `devops-engineer` | 3,7 → 3,2 KB | K-1, K-2; secret/onay paragraflarında `ops-safety` ile örtüşme sıkıştırılır (kanca da zorluyor) | Base64 Secret şifreleme değildir; secret'lar harici depodan (ör. External Secrets) gelir; apply sonrası `rollout status` kapısı; CI işlerinde en az `permissions:` + bulut için OIDC |
| `devops-operator` | 4,4 → 3,9 KB | Yalnız K-1/K-2 ve `devops-engineer` ile aynı "Never reset…" cümlesi. **Güvenlik içeriğini sıkıştırma**: yüksek riskli agent, her madde bir olay sınıfını kapatıyor | — |
| `engineering-software-architect` | 1,8 → 1,6 KB | K-1, dil cümlesi | — |
| `scope-advisor` | 3,7 → 3,1 KB | "What to check" 1. maddedeki uzun örnek listesi yarıya; `description` 519 → ~380 (tetik koşulu kalır) | — (`ACTION FOR MAIN SESSION` bloğu aynen kalmalı; A-02 deneyleri ona dayanıyor) |
| `frontend-browser-tester` | 4,3 → 3,7 KB | Hedef seçimi (git kademeleri) 4 satırdan 2'ye; GIF ve diyalog kuralları kısalır | Konsolu desenle oku; kimlik bilgisi girmeden önce izin; tekrarlanan akışlar Playwright'a önerilir (bu agent yalnız keşif kontrolü). Chrome kuralları **gövdede kalmalı** (alt-agent ana sistem prompt'unu görmez) |

### SEO (8) — zaten sıkı, asıl iş güncellik

| Agent | Şimdi → hedef | Kes / düzelt | Ekle (sözleşmeye, tarihli) |
| --- | --- | --- | --- |
| Hepsi | — | K-1 (SEO'ya özgü profil cümlesi), K-4 çift "Do not spawn agents" | `seo-report-contract.md`'ye "Güncel gerçekler — son doğrulama 2026-12-04" bölümü |
| `seo-technical-specialist` | 2,3 → 2,1 KB | Şema listesinde **`FAQPage` kaldır**: FAQ rich result 2026-05-07'den beri tüm sitelerde yok, doküman 2026-06-15'te kaldırıldı ([updates](https://developers.google.com/search/updates)). HowTo de listede yok | Yalnız Google arama galerisindeki türler rich result verir; CWV: LCP ≤2,5 s, INP ≤200 ms, CLS ≤0,1 (p75); Next.js'te `generateMetadata`'da `params` Promise, `metadataBase` |
| `seo-ai-search-specialist` | 1,7 → 1,7 KB | — | AI arama optimizasyonu = SEO (indekslenen, snippet'e uygun, özgün içerik); `llms.txt`/AI'a özel dosya/şema gerekmez (Google, 2026-06/12); Search Console "Search generative AI" Include/Exclude ayarı (2026-08-31) ve Generative AI performans raporu; `Google-Extended` AI Overviews'tan çıkarmaz; Bing AI Performance atıf gösterir, tıklama göstermez |
| `seo-data-analyst` | 1,7 → 1,6 KB | — | GSC 16 ay (geçmiş için BigQuery dışa aktarım), nadir sorgular anonim, marka/marka dışı filtresi; GA4 eşikleme ve modellenmiş veri raporlama kimliğine bağlı; AI Mode trafiği Performance toplamında |
| `seo-offpage-specialist` | 1,4 → 1,3 KB | — | Spam tanımına "AI yanıtlarını manipüle etme" eklendi (2026-05-15); disavow yalnız ücretli/şema bağlantılar için (zaten büyük ölçüde var) |
| `seo-local-international-specialist` | 1,7 → 1,6 KB | — | hreflang: ISO 639-1 dil + isteğe bağlı ISO 3166-1 bölge; yalnız bölge kodu geçersiz; `x-default`; Google dil tespitinde hreflang/`lang` kullanmaz; uluslararası sürümler için robots.txt tavsiyesi kaldırıldı (2025-06) |
| `seo-content-strategist` | 1,6 → 1,5 KB | — | Ölçekli içerik kötüye kullanımı insan ya da AI üretimi fark etmez; "helpful content" ayrı sistem değil, çekirdek sıralamanın parçası |
| `seo-keyword-research-specialist` | 1,7 → 1,6 KB | — | GSC marka filtresi ve AI sorgu grupları kanıt kaynağı olabilir |
| `seo-lead` | 2,9 → 2,5 KB | P0–P3 tanımı sözleşmede zaten var → agent'ta yalnız atıf | — |

### ASO (6) — en büyük sıkıştırma (K-5)

Ortak sözleşmeye taşınacaklar: profil `ASO` girdi listesi; huni aşamaları (gösterim → sayfa ziyareti → yükleme tıklaması →
edinim → ilk değerli eylem) + pay/payda + ücretli/organik ayrımı; deney şablonu (hipotez, kontrol, varyant, birincil
metrik, karar kuralı; yetersiz veride kazanan yok); "resmi Apple/Google dokümanına dayan, erişemezsen iste ve
doğrulanmamış işaretle"; güvenlik yasakları (konsol yazma, yayın, canlı deney, reklam harcaması, sahte yorum, anahtar
kelime doldurma). Agent'larda yalnız uzmanlık maddeleri kalır.

Sözleşmeye eklenecek güncel gerçekler (son doğrulama 2026-12-04):

| Konu | Gerçek | Kaynak |
| --- | --- | --- |
| Apple alanları | Ad 30, alt başlık 30, **anahtar kelime 100 bayt** (çok baytlı dillerde karakter < 100), tanıtım metni 170 (aramayı etkilemez), açıklama 4000 (anahtar kelime alanı değil) | [App Store Connect Help](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information) |
| Apple CPP / PPO | Özel ürün sayfası **70**, anahtar kelime atanıp **organik aramada** görünebilir; PPO 3 deneme, en çok 90 gün, yalnız ikon/ekran görüntüsü/önizleme | [CPP](https://developer.apple.com/app-store/custom-product-pages/), [PPO](https://developer.apple.com/app-store/product-page-optimization/) |
| Apple ekran görüntüsü | Zorunlu: iPhone 6,1" sınıfı + iPad 13"; 6,9" isteğe bağlı, 6,5" yalnız yedek | [Screenshot specs](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications) |
| Play alanları ve politika | Başlık 30, kısa açıklama 80; başlık/ikon/öne çıkan görselde emoji, BÜYÜK HARF, "#1/Best/Free/Sale" yok | [Play Help 9898842](https://support.google.com/googleplay/android-developer/answer/9898842) |
| Play deney ve listeler | Deneyde ≤2 varyant + kontrol, hedef metrik tekil tıklama; özel mağaza listesi ≤50, **arama anahtar kelimesine göre** hedeflenebilir | [6227309](https://support.google.com/googleplay/android-developer/answer/6227309), [9867158](https://support.google.com/googleplay/android-developer/answer/9867158) |
| Play metrikleri | 2026 ortasından beri ana metrik tekil tıklama; **"Conversion rate" yerine CTR** | [9859173](https://support.google.com/googleplay/android-developer/answer/9859173) |
| Doğrulanmamış | Play açıklama 4000; Apple'ın ekran görüntüsü metnini indekslediği iddiası (yalnız ASO firmaları); WWDC 2026 "Creative Assets" **[3P]** | — |

| Agent | Şimdi → hedef | Kalan uzmanlık çekirdeği |
| --- | --- | --- |
| `aso-lead` | 4,0 → 2,0 KB | Sorun ayrımı (keşif / sayfa dönüşümü / aktivasyon), uzman seçimi ve girdi paketleri, bağımlılık/paralellik, birleştirme |
| `aso-search-specialist` | 3,6 → 1,8 KB | Mağaza×ülke×dil niyet haritası, rakip gözlem kaydı (URL/tarih/alan), terim→alan eşlemesi (Apple bayt sınırı) |
| `aso-copy-localization-specialist` | 4,0 → 2,0 KB | Yerelleştirme (çeviri değil), alan bazlı taslak, tam metinde karakter/bayt sayımı, dayanaksız iddiayı kopyalanabilir metne koymama |
| `aso-creative-specialist` | 3,3 → 1,8 KB | Görüntüleme boyutunda okunabilirlik, ilk 1–3 kare, ekran sırası/video akışı brief'i, tek değişkenli varyant |
| `aso-growth-analyst` | 3,9 → 2,3 KB | Metrik adı/birim/saat dilimi/atıf penceresi kaydı, taban çizgisi, örneklem/güç, önceden bildirilen karar kuralı |
| `aso-release-reviewer` | 3,7 → 2,0 KB | `NEEDS:` + `VERDICT:` kuralları (lint), iddia↔kanıt eşleşmesi, sürüm/yerel kapsamı |

### Bakım agent'ları (4)

| Agent | Bulgu | Öneri |
| --- | --- | --- |
| Dördü | "Full read (mandatory)" paragrafı ~700 bayt ×4; linter check 10 birebir aynılığı zorluyor. Resmi rehber: Opus 5 doğrulama talimatlarına aşırı uyar | Kuralı koru, ~350 bayta indir (aynı anlam: "tamamını okumadığın dosya hakkında hüküm verme; okunamıyorsa UNCLEAR"); linter check 10 yeni metne göre |
| `kit-agent-linter` (5,9 KB) | Mekanik kontrol 1, 2, 5, 6, 11 `lint_plugin.py`'de zaten var (check 12 bunu söylüyor) | Bu maddeleri "lint_plugin.py kapsar" tek satırına indir; elle kalan: 3, 4, 7, 8, 9, 10 + yargı kontrolleri. K-10 (izinli frontmatter anahtarları) ve Codex `sandbox_mode` gerçeği (K-9) eklenir → ~4 KB |
| `kit-doc-sync` | Kaynak→doküman eşlemesi değerli | Yalnız tam okuma paragrafı; K-9 sonucu "sandbox" iddiası için kontrol |
| `kit-prompt-sync`, `kit-release-notes` | Sıkı | Yalnız tam okuma paragrafı |

## 4. Beklenen sonuç

| Ölçü | Şimdi | Hedef |
| --- | --- | --- |
| Plugin agent gövdeleri | 84 KB | ~60 KB (−%28; ASO −%47, çekirdek −%15, SEO −%7) |
| Plugin `description` toplamı (her oturum) | 9,5 KB | ~7,5 KB |
| Bakım agent'ları | 32,8 KB | ~28 KB |
| Eskimiş iddia | FAQPage önerisi, Play "conversion rate", OWASP 2021 çerçevesi, blanket memoization, Codex sandbox varsayımı | 0 |

## 5. Uygulama planı (önerilen sıra)

1. **Doğrula (P0):** K-9 Codex sandbox deneyi; sonucu `13-implementation-status.md`'ye yaz.
2. **Taban çizgisi:** mevcut 13 eval'i koş (`claude plugin eval`, `--runs 1`); ASO için 2 eval ekle ve koş.
3. **Ortak katman:** `aso-report-contract.md` + `build-codex.py` Codex özeti; `seo-report-contract.md`'ye tarihli gerçekler;
   `lint_plugin.py`'ye izinli frontmatter anahtarları. Lint'in aradığı dizgiler (`Project profile`, `spawn agents`,
   `The profile's \`Hard limits\``, `STATUS:`, `VERDICT: PASS/FAIL`, `UNCLEAR`, `NEEDS:`, `Caller passes`) korunur.
4. **Agent'lar, plugin plugin:** ASO → çekirdek → SEO → bakım. Her adımda `python3 scripts/lint_plugin.py`,
   `python3 scripts/build-codex.py` (+ `--check`), ilgili eval'ler.
5. **Senkron:** `kit-agent-linter`, `kit-doc-sync` (README/inventory/agent-requirements boyut ve iddiaları),
   `kit-prompt-sync` (profil gereksinimi değişmiyorsa NO-CHANGE beklenir), `kit-release-notes` (davranış değişen
   reviewer maddeleri → `[minor]` önerilir).

Riskler: (a) ASO'da referans dosyasını okumayan bir model ortak kuralı kaçırır → eval ile ölç, gerekirse en kritik iki
kuralı (uydurma metrik yok, yazma yok) agent'ta tek cümle bırak; (b) tarihli gerçekler eskir → sözleşmede tarih +
`kit-doc-sync`'e "son doğrulama 6 aydan eski" uyarısı düşünülebilir; (c) sıkıştırma reviewer'ın kontrol listesinden
madde düşürürse sessiz kalite kaybı olur → reviewer'larda **madde silme, yalnız ifade kısaltma**.

## 6. Uygulama sonucu (2026-12-04)

| Ölçü | Önce (`5d17a7b`) | Sonra | Hedef |
| --- | --- | --- | --- |
| Çekirdek gövdeler (15) | 46,7 KB | 45,5 KB (−%3) | −%15 |
| ASO gövdeler (6) | 22,5 KB | 11,4 KB (−%49) | −%47 |
| SEO gövdeler (8) | 14,9 KB | 15,1 KB (+%2) | −%7 |
| Plugin gövdeleri toplam | 84,1 KB | 72,1 KB (−%14) | −%28 |
| Plugin `description` toplamı | 9,9 KB | 9,4 KB (−%5) | ~−%20 |
| Bakım agent gövdeleri | 18,7 KB | 17,0 KB (−%9) | — |
| Ortak sözleşmeler | SEO 2,5 KB | SEO 4,7 KB + ASO 4,6 KB | — |

Sapmalar ve nedenleri:
- **Çekirdek ve SEO hedefin altında:** reviewer'larda madde silinmedi (§5 risk c), yeni güncel kontroller eklendi;
  `kit-agent-linter`'ın kayıp kural taraması sonrası birkaç ifade geri kondu. SEO zaten sıkıydı; iş güncellikti.
- **Tek bir ASO/SEO agent çağrısının bağlamı büyüdü:** agent sözleşmeyi okuduğunda ASO çağrısı ~3,8 KB'tan ~6,5 KB'a
  çıkar (gövde + sözleşme), çünkü sözleşme yeni tarihli mağaza gerçeklerini taşır. Kazanç tekrarın kalkması ve tek
  kaynaktır, çağrı başına token değil. Codex TOML'ları sözleşmeyi satır içi taşıdığı için aynı şekilde büyüdü.
- **`description`:** yalnız ASO ve `scope-advisor` kısaldı; reviewer açıklamaları lint'in istediği girdi listesini taşıdığı
  için bırakıldı.

Durum: K-1, K-2, K-3, K-4, K-5, K-6, K-9, K-10, K-11 uygulandı; K-7 kısmen; K-8 ve K-12 bilinçli olarak yapılmadı. K-9
deneyi ve eval sonuçları: [13-implementation-status.md](13-implementation-status.md).
