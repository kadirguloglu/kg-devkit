# Agent gereksinimleri

Her agent'ın çalışmak için neye ihtiyaç duyduğunun tek yerde özeti. Alan adları
[project-profile-template.md](project-profile-template.md) içindeki `## Project profile` alanlarıdır.
Profil yoksa agent'ların çoğu `package.json`/README/koddan çıkarım yapar ve raporda söyler; duranlar (`devops-operator`,
dev URL/test girişi bulamayan `frontend-browser-tester`) ve diğer istisnalar aşağıdaki "profil yoksa" sütunundadır.

## Özet tablo

| Agent | Tür / araçlar | Profil alanları | Projede olması gereken | Profil yoksa / uygulanamazsa |
| --- | --- | --- | --- | --- |
| `backend-developer` | yazar (`Edit, Write, Bash`) | Layers/dirs, Commands, Rule docs, Conventions, Persistence (ORM + migration artefaktları), Hard limits | backend dizini, build/test komutu | koddan çıkarım, raporda belirtir |
| `backend-test-developer` | yazar | Layers/dirs (test dizini), Rule docs (tests), Commands (focused/full test), Tenancy (kiracılar arası test yalnız kiracılı projede), API contract (sözleşme düzeyi test, yalnız projede zaten varsa), Hard limits | test projeleri, fixture'lar | test projelerinden çıkarım; sözleşme testi aracı kurmaz, boşluğu `HANDOFF`'ta bildirir |
| `database-reviewer` (model: opus) | salt-okuma (`Read, Grep, Glob`) | Persistence (ORM, migration artefaktları), Tenancy, Conventions (soft delete, para/tarih, başarısız yazma temizliği), Rule docs | ORM/migration dizini; ana oturum diff ve komut kanıtı verir | stack'i koddan çıkarır, doğrulayamadığını yazar |
| `tenant-security-reviewer` (model: opus; kiracısız projede de genel yetki ve girdi işleme güvenliği) | salt-okuma | Tenancy, Security review (yetki modeli + güvenlik kural belgesi), Conventions (kimlik yeniden kullanımı, sunucu-otoriter hesaplamalar), Persistence (filtre bypass API'leri), teknik doküman bölümleri (güvenlik, depolama, arka plan işleri) | yetki modeli (`Tenancy: none` veya kiracı yoksa kiracı kontrolleri atlanır; düz yetki, sahiplik ve girdi işleme incelenir) | modeli koddan çıkarır, varsayımları yazar |
| `api-contract-reviewer` (model: opus) | salt-okuma | API contract (şema, tip üretimi, versiyonlama), Layers/dirs, Conventions (hata/Result) | ana oturum diff ve varsa üretilmiş şema/komut kanıtı verir | sözleşme yüzeyini controller/DTO/frontend API katmanından çıkarır |
| `dependency-supply-chain-reviewer` (model: opus) | salt-okuma | Dependencies (lisanslar, tarama komutu, sabitleme politikası), Hard limits | manifest/lockfile; ana oturum varsa audit çıktısını verir | manifest ve workflow dosyalarını kendisi bulur, doğrulayamadığını yazar |
| `performance-reviewer` | salt-okuma | Performance (bütçe, sıcak yollar, hacim), Layers/dirs, Commands | ana oturum diff ve varsa ölçüm verir | bütçe/hacim varsayar ve söyler; ölçümsüz bulguyu "needs measurement" işaretler |
| `observability-reviewer` | salt-okuma | Observability (log/metrik/trace kuralları, hassas veri, sağlık), Conventions (hata), Rule docs | ana oturum diff verir | log/metrik yığınını koddan çıkarır, doğrulayamadığını yazar |
| `accessibility-reviewer` | salt-okuma | Accessibility (hedef standart ve seviye, desteklenen yardımcı teknolojiler, bileşen kütüphanesi, tarama komutu), Rule docs | ana oturum diff ve varsa tarama/ekran okuyucu kanıtı verir | WCAG 2.2 AA varsayar ve söyler; ölçümsüz kontrast bulgusunu "needs measurement" işaretler |
| `correctness-reviewer` | salt-okuma | Layers/dirs, Conventions (hata, para/tarih, sunucu-otoriter hesaplamalar), Rule docs | ana oturum diff, amaçlanan davranış (görev, issue, kabul ölçütü) ve varsa test çıktısı verir | kuralları çevredeki koddan çıkarır; diff yoksa `NEEDS: diff`, amaç verilmediyse `NEEDS: intent` ve `VERDICT: UNCLEAR` döner, amaçsız genel hata taraması için istemcinin yerleşik kod incelemesini işaret eder |
| `seo-technical-specialist` | salt-okuma (`Read, Grep, Glob`; sonnet) | SEO site/framework/sitemap/markets (isteğe bağlı) | ilgili URL veya kaynak/crawl kanıtı | kaynak kodu ve canlı gözlemi ayırır; deploy/index durumunu varsaymaz |
| `seo-keyword-research-specialist` | salt-okuma (sonnet) | SEO markets/languages/audience/pages/competitors (isteğe bağlı) | hedef pazar/dil ve varsa Search Console/SEO tool export'u | araç verisi yoksa hacim, zorluk veya sıralama uydurmaz |
| `seo-content-strategist` | salt-okuma (sonnet) | SEO audience/markets/languages/pages/constraints (isteğe bağlı) | hedef sayfa(lar), varsa hedef pazar/dil | doğrulanmamış ürün, fiyat, hukuk veya tıp iddiası eklemez |
| `seo-offpage-specialist` | salt-okuma (sonnet) | SEO site/market/competitors (isteğe bağlı) | backlink/mention export'u varsa | kanıtsız profil etkisi iddia etmez; manipülatif link ve otomatik spam önermez |
| `seo-data-analyst` | salt-okuma (sonnet) | SEO conversion goals, analytics/Search Console, baseline (isteğe bağlı) | ölçüm export'u varsa | veri yoksa analiz iddiası değil ölçüm planı; GSC clicks ile GA4 sessions farklıdır |
| `seo-ai-search-specialist` | salt-okuma (sonnet) | SEO site/markets/languages/brand facts (isteğe bağlı) | AI arama gözlemi varsa platform, sorgu, pazar ve tarih | gözlem yoksa hipotez; alıntılanma/schema/GEO faktörü garantisi vermez |
| `seo-local-international-specialist` | salt-okuma (sonnet) | SEO business type, countries/languages/URLs (isteğe bağlı) | yerel işletme veya çok dilli/çok bölgeli hedef | hiçbiri yoksa `NOT-APPLICABLE` döner |
| `seo-release-reviewer` (model: opus) | salt-okuma | SEO site/framework/markets/sitemap (isteğe bağlı), Report language, Finish gate (geçti ifadesi) | ana oturum web sitesi diff'ini, değişen dosyaları ve varsa build çıktısı veya render edilmiş HTML'i verir | diff yoksa `NEEDS:` ve `VERDICT: UNCLEAR` döner; çalışma zamanı yapılandırmasına bağlı sonucu `NEEDS:` ile ister |
| `scope-advisor` | salt-okuma | Scope mechanisms, Tenancy, Report language | **çok kiracılı/çok müşterili ürün**; yalnız profilde `Scope mechanisms` varken ve istek limit/varsayılan/kural/format/izin/bildirim/isteğe bağlı akış değiştirirken çağrılır | `Tenancy: none` veya kiracı yoksa `NOT-APPLICABLE` döner ve durur |
| `frontend-developer` | yazar | Layers/dirs, Commands (lint/typecheck/build/test), Rule docs, Hard limits | frontend dizini | `package.json`'dan çıkarım |
| `mobile-developer` | yazar | Layers/dirs (mobil dizin), Mobile (framework, hedef platformlar ve en düşük OS sürümleri, lint/typecheck/build/test komutları, native proje konumları), Rule docs, Hard limits | mobil uygulama dizini | manifest dosyalarından (`package.json`, `pubspec.yaml`, Gradle/Xcode) çıkarım; profilde komutu olmayan native build'i `NOT RUN` yazar; ayrı mobil test agent'ı yoktur, testi brief isterse kendisi yazar, istemezse eksik testi `HANDOFF`'ta bildirir |
| `frontend-test-developer` | yazar | Commands (focused/full test; e2e için start), Rule docs (tests), E2E tests (isteğe bağlı), Dev app (test girişi, yalnız yerel dev host'ta; e2e için), Hard limits | frontend test konumu | `package.json` ve mevcut testlerden çıkarım; `E2E tests` alanı yoksa uçtan uca test yazmaz, çatı kurmaz, akışı `HANDOFF`'ta bildirir; e2e için uygulama kapalıysa yalnız profilin start komutuyla başlatır, komut yoksa veya reddedilirse `STATUS: BLOCKED` ve tam komutu bildirir |
| `frontend-browser-tester` | tester (kod yazmaz; Chrome araçları) | Layers/dirs (frontend src), Commands (start/status), Dev app (url + test login), Router/navigation files, Report language, Hard limits | **Claude in Chrome eklentisi**, çalışan dev uygulaması | dev URL veya test login bulunamazsa `STATUS: BLOCKED` ile eksik olanı bildirir |
| `devops-engineer` | yazar (`Bash` dahil) | Production (sahip olunan yollar, hedef ortam, deploy/status komutu, topoloji, registry, runbook), Report language, Hard limits | deploy/manifest/CI dosyaları | Production girdisi yoksa yalnız statik dosyaya bakar, canlı komuttan önce hedefi sorar |
| `devops-operator` (model: opus) | yazar, yüksek etkili | Production (hedef, secret konumları, registry, topoloji, runbook), Hard limits | kullanıcının **o işlem için açık onayı** (ana oturum iletir) | Production girdisi veya o komutlar için kullanıcı onayı yoksa planı `STATUS: BLOCKED` ile döner; onayı ana oturum alır |
| `aso-search-specialist` | salt-okuma (`Read, Grep, Glob`) | ASO (isteğe bağlı), Report language | hedef mağaza/pazar, listeleme, sorgu ve varsa rakip kanıtı | eldeki kanıtla anahtar kelime ve alan haritası çıkarır, aday niyetleri hipotez olarak işaretler |
| `aso-copy-localization-specialist` | salt-okuma | ASO (isteğe bağlı), Report language | hedef mağaza/dil, doğrulanmış özellikler, varsa arama bulguları ve mevcut metin | kanıtlı iddialarla metin ve karakter sayıları verir, eksik doğrulamaları listeler |
| `aso-creative-specialist` | salt-okuma | ASO (isteğe bağlı), Report language | hedef mağaza/pazar, ürün faydası ve varsa mevcut görseller ile dönüşüm verisi | eldeki kanıtla tasarım brief'i, ekran sırası, video akışı ve varyant hipotezleri verir |
| `aso-growth-analyst` | salt-okuma | ASO (isteğe bağlı), Report language | varsa dönem, segment, mağaza ve olay verisi ile deney girdileri | ölçüm veya deney planını tamamlar, eksik verinin etkisini açıklar ve yetersiz örneklemde kazanan ilan etmez |
| `aso-release-reviewer` (model: opus) | salt-okuma | ASO (isteğe bağlı), Report language, Finish gate (geçti ifadesi) | ana oturum mağaza taslağı veya diff, değişen varlıklar ve varsa ölçüm kanıtı verir | eldeki kapsamı inceler, hüküm için gereken kanıt eksikse `NEEDS:` ve `VERDICT: UNCLEAR` döner |

ASO agent'ları ve `aso-audit` `kg-devkit-aso`, SEO agent'ları ve `seo-audit` `kg-devkit-seo` plugin'indedir; çekirdek `kg-devkit`'ten
ayrı kurulur. ASO alanı ve konsol erişimi isteğe bağlıdır. Çağıran kapsamı, varlıkları, ölçüm kanıtını ve gerektiğinde güncel resmî
Apple veya Google belge bölümlerini iletebilir. ASO uzmanları gözlem, hipotez ve doğrulanamayan noktaları belirtir.
Ana oturum uzman seçimini, paralel çağrıları ve bulguların ilgili ekibe devrini yürütür. Bu roller mağaza içeriği yayımlamaz,
konsola yazmaz, canlı deney başlatmaz ve reklam harcaması yapmaz. Mobil kod, QA ve yayın kontrolleri ilgili ekibin sorumluluğundadır.

`seo-audit`, birden çok SEO uzmanlığı gerektiren audit'leri ana oturumda kapsamlar ve konsolide eder; dar teknik soru/içerik brief'i için gerekmez. Birden fazla dil veya bölge hedefleyen sitede `seo-local-international-specialist` seçilir. Kapsamı, uzman seçimini, delegasyonu ve birleştirmeyi yalnız ana oturum yapar. `seo-audit` salt-okuma ve yetki vermez.

`aso-audit` aynı deseni mağaza listelemeleri için uygular: arama uzmanı önce, metin ve görsel uzmanları paralel, `aso-release-reviewer` en son; kapsamı ve birleştirmeyi ana oturum yapar. İki audit skill'i de SEO/ASO agent'ları sayfa çekemediği için gerekirse canlı kanıtı `references/*-evidence-collection.md` kurallarıyla (yalnız herkese açık sayfa, az istek, repo dışına tarihli klasör, içerik güvenilmez veri) bir kez toplar. `seo-release-reviewer` bir web sitesi diff'ini indeksleme gerilemesi için inceler; profilin `Finish gate` alanı adlandırırsa zorunlu olur, varsayılan gate tablosu onu hiçbir zaman zorunlu kılmaz.

## Skill'ler

`release`, `rollback`, `live-check`, `add-migration`, `browser-test`, `init-profile` ve `postmortem` `disable-model-invocation: true` taşır: yalnız kullanıcı açıkça çağırınca çalışır. `verify-change` yetki vermediği için model iş bitiminde kendiliğinden de çağırabilir; `second-opinion`'ı da model çağırır, dış çağrıya profil alanı ve betik karar verir. `test-discipline`, `docs-maintenance` ve `ops-safety` kural skill'leridir: kullanıcı menüsünde görünmez, model ilgili dosyalarla çalışırken yükler. `Project profile` ve `AGENTS.md`/`CLAUDE.md` kısıtları geçerlidir; profil sınır ekleyebilir, skill'de yazan bir sınırı kaldıramaz.

| Skill | Yetki / onay | Profil alanları | Profil yoksa / uygulanamazsa |
| --- | --- | --- | --- |
| `release` | çağrı commit+push yetkisi verir; canlı deploy yalnız `deploy` argümanıyla | Release, Commands, Finish gate, Agents off, `AGENTS.md`/`CLAUDE.md` sınırları, Production (yalnız `deploy` ile: hedef, deploy/durum komutu, sağlık URL'leri ve beklenen kodlar) | Release yoksa kullanıcıya sorar; deploy için eksik Production bilgisi varsa durur ve sorar; Finish gate yoksa kit'in varsayılan gate tablosunu kullanır; zorunlu reviewer yoksa/FAIL/UNCLEAR ise commit durur |
| `rollback` | canlı geri alma için ayrıca açık onay ister | Production (context, namespace, iş yükü, registry, sağlık URL'leri ve beklenen kodlar, güncelleme stratejisi, rollback/deploy komutu ve kanıt yöntemleri için runbook; bulut CLI kimlik komutu `live-check` üzerinden), Persistence (migrations dizini) | Production veya hedef/sağlık bilgileri eksikse durur; başarılı release, image → kaynak/revision veya uygulanan şema kanıtı eksikse plan engelli, uygulama yok |
| `live-check` | salt-okuma | Production (context, namespace, durum komutu, bulut CLI kimlik komutu, iş yükü adları, sağlık URL'leri ve beklenen kodlar, runbook) | Production veya zorunlu hedef/sağlık bilgileri eksikse durur ve sorar |
| `add-migration` | commit/push/deploy/veritabanı yetkisi vermez | Persistence, Conventions, Finish gate, Agents off, Report language | Persistence yoksa ORM araçlarını bulur, komutu onaylatır; Finish gate yoksa kit'in varsayılan gate tablosunu kullanır; gate belirsizse veya zorunlu review yoksa/FAIL/UNCLEAR ise doğrulandı demez |
| `verify-change` | commit/push/deploy yetkisi vermez; model de çağırabilir | Commands, Rule docs, Finish gate, Agents off, Report language | profil yoksa genel kural: koddan çıkarım ve raporda belirtme; Finish gate yoksa kit'in varsayılan gate tablosunu kullanır; zorunlu review yoksa/FAIL/UNCLEAR ise doğrulama engelli |
| `browser-test` | commit/push/deploy yetkisi vermez; `frontend-browser-tester` agent'ında, sonucu bekleyerek (`background: false`) çalışır | `frontend-browser-tester` satırındaki alanlar, Agents off | agent'ın davranışı geçerli; `Agents off` agent'ı listeliyorsa test yapmaz, kapalı olduğunu söyler |
| `init-profile` | yalnız proje dosyası yazar (profil; istenirse `REVIEW.md`, PR şablonu, `.claude/security-patterns.json`, `.claude/claude-security-guidance.md`; `Agents off` yazıldıysa ve kullanıcı isterse `.claude/settings.json` veya `.claude/settings.local.json` içine yalnız `permissions.deny` `Agent(...)` kuralları); commit/push, plugin kurulumu, başka ayar değişikliği, proje komutu veya canlı bağlantı yetkisi vermez; secret değeri yazmaz (tek istisna: yalnız yerel dev host'taki atılabilir hesabın, repoda zaten belgeli `Dev app` test parolası, kullanıcı onaylarsa) | mevcut profilin tüm alanları (varsa); şablon skill'in yanındadır | profil yoksa repodan çıkarır ve her alanı kullanıcıya sorar; kullanıcının kabul etmediği parçayı yazmaz; `security-guidance` plugin'i olmayan istemcide desen dosyası yazmaz |
| `postmortem` | yalnız postmortem belgesini yazar (taslak onayından sonra); canlı sistemde komut çalıştırmaz, secret veya iş verisi okumaz, commit/push yapmaz | Production (iş yükleri, sağlık URL'leri, runbook, postmortem dizini), Observability, Report language | olay sürüyorsa durur (önce `live-check`/`rollback`); kanıt eksikse kullanıcıdan ister, bilinmeyeni `UNKNOWN`, doğrulanmayanı `HYPOTHESIS` yazar; dizin yoksa yolu sorar (`docs/postmortems/` önerir) |
| `seo-audit` | salt-okuma; harici yayın/hesap değişikliği veya kod yetkisi vermez | SEO (isteğe bağlı), Agents off, Report language | alanlar yoksa mevcut kanıtla sınırlı audit; yalnız gereken SEO agent'larını seçer |
| `aso-audit` | salt-okuma; mağaza konsolu, yayın, deney veya reklam yetkisi vermez | ASO (isteğe bağlı), Agents off, Report language | alanlar yoksa mevcut kanıtla sınırlı audit; yalnız gereken ASO agent'larını bağımlılık sırasıyla seçer |
| `second-opinion` | dosya/komut yetkisi vermez; model çağırabilir; soru ve agy'nin okuduğu repo dosyaları Google'a (Antigravity CLI) gider; `ask` modunda her çağrıda onay | Second opinion (isteğe bağlı) + kullanıcının `~/.config/kg-devkit/second-opinion` onay dosyası | kullanıcı onayı yoksa, alan yoksa, değer geçersizse veya `AGENTS.md`/`CLAUDE.md` çelişirse `off`: agy hiç çağrılmaz; agy kurulu/oturum açık değilse atlanır |
| `test-discipline`, `docs-maintenance`, `ops-safety` | yetki vermez; `rules/*.md` kurallarının plugin içindeki karşılığı (üretilir) | yok (repo kuralları ve profil önceliklidir) | genel kurallar geçerli |

Varsayılan gate tablosu `plugins/kg-devkit/references/finish-gate-default.md`, çağıran ↔ agent devir sözleşmesi
`references/review-packet.md` dosyasındadır; skill'ler bunları gerektiğinde okur.

`release deploy`, `live-check` ve `rollback` için deploy/sağlık değerlerinin kaynağı `Production`'dır; yalnız orada
eksik olan değerler eski `Release` girdisinden alınabilir. İki kaynaktaki değerler çelişirse işlem durur.
Rollback runbook'u başarılı release, image digest → kaynak commit/revision ve uygulanan şema için salt-okunur
kanıt yöntemlerini belirtir. Git geçmişi tek başına canlı şema veya başarılı rollout kanıtı değildir.

## Agent kapatma (`Agents off`)

Bir projede kullanılmayacak kit agent'ları iki katmanla kapatılır:

1. **Profil alanı** (Claude ve Codex): `- Agents off: frontend-developer, frontend-test-developer (frontend ayrı ekipte)`.
   Ana oturum bu agent'lara iş vermez, iş ana oturumda kalır. `verify-change`, `release` ve `add-migration` listedeki
   agent'ı çağırmaz (listedeki zorunlu reviewer engeller, aşağıya bak); `browser-test`, `seo-audit` ve `aso-audit`
   onu çağırmaz ve atlandığını söyler.
2. **Zorlama** (yalnız Claude Code): `.claude/settings.json` (takım) veya `.claude/settings.local.json` (yalnız sen)
   içinde `permissions.deny`. Ad plugin önekiyle yazılır (`kg-devkit:`, `kg-devkit-aso:`, `kg-devkit-seo:`):

   ```json
   { "permissions": { "deny": ["Agent(kg-devkit:frontend-developer)", "Agent(kg-devkit:frontend-test-developer)"] } }
   ```

   Claude Code 2.1.352 ile bir kez denendi (`--disallowedTools "Agent(kg-devkit:scope-advisor)"`): çağrı
   `has been denied by permission rule` hatasıyla reddedildi ve agent, modelin gördüğü agent listesinde yoktu; yani
   açıklaması bağlama girmez. Codex'te karşılığı yoktur; orada sınır profil satırıyla talimat düzeyindedir.

Kurallar:
- Gate'in zorunlu kıldığı reviewer (varsayılan tabloda `database-reviewer`, `tenant-security-reviewer`,
  `api-contract-reviewer`, `dependency-supply-chain-reviewer`) `Agents off` ile gate'ten çıkmaz: listedeyken
  tetiklenirse çalışamaz sayılır, doğrulama ve commit engellenir. Gate'ten çıkarmak için profile o reviewer'ı içermeyen
  bir `Finish gate` yazılır. `init-profile` bu birleşimi yazmaz.
- Tek müşterili projede `tenant-security-reviewer`'ı kapatma, `Tenancy: none` yaz: reviewer kiracı kontrollerini atlar,
  yetki, sahiplik, injection/XSS ve secret incelemesini sürdürür.
- ASO veya SEO ekibinin tamamı gereksizse o plugin'i kurma; `Agents off` tek tek agent içindir.

## Ortak kurallar (tüm agent'lar)

- **Çalışma kaydı:** Claude'da `hooks/agent_run_log.py` kancası her agent başlangıç ve bitişini plugin veri dizinindeki
  `agent-runs.jsonl` dosyasına yazar (yalnız agent türü, zaman, izin modu ve `VERDICT`/`STATUS` değeri; model bağlamına
  girmez; `KG_AGENT_LOG=off` kapatır; özet: `python3 agent_run_log.py --summary <dizin>`). Codex'te kanca olmadığı için
  üretilen agent'lar ilk satırda `<agent> çalışmaya başladım.`, son satırda `<agent> çalışmam tamamlandı.` yazar
  (metni `scripts/build-codex.py` ekler).
- **Profil önce:** `AGENTS.md`/`CLAUDE.md` içindeki `## Project profile` bölümü esas alınır; bölüm zaten bağlamdaysa
  dosya yeniden okunmaz.
- **Rapor dili:** profildeki `Report language`; yoksa kullanıcının isteği.
- **Agent çağırmama:** agent'lar başka agent başlatmaz (reviewer ve scope-advisor kullanıcıya soramaz; soruyu ana oturum sorar).
- **Reviewer çıktısı:** `database-reviewer`, `tenant-security-reviewer`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`, `performance-reviewer`, `observability-reviewer`, `accessibility-reviewer`, `correctness-reviewer`, `aso-release-reviewer` ve `seo-release-reviewer` raporunda tek `VERDICT: PASS / FAIL / UNCLEAR` satırı verir. Profil farklı bir geçme ifadesi adlandırıyorsa onu da yazar. İnceleme girdisi (kod reviewer'ları için diff, ASO için mağaza taslağı veya diff, SEO için web sitesi diff'i) verilmediyse `NEEDS:` ile eksik girdiyi ve `VERDICT: UNCLEAR` sonucunu bildirir. Çağıranın vereceği girdi her reviewer'ın `description` alanında yazar.
- **Sonuç satırı zorlaması:** Claude'da `hooks/require_outcome.py` (SubagentStop) `VERDICT:` satırı olmayan reviewer raporunu ve `STATUS:` satırı olmayan yazar agent raporunu bir kez geri çevirir; agent satırı ekleyip bitirir. Rapor agent dökümündeki son `SubagentHandback` çağrısından, çağrı yoksa `last_assistant_message` alanından okunur (handback önceliklidir; çalışma kaydı da aynı). Codex'te yoktur. `KG_REQUIRE_OUTCOME=off` kapatır.
- **Doğrulama hatırlatması:** Claude'da `hooks/verify_reminder.py` (Stop) ana oturum repoda dosya değiştirip `verify-change` çalıştırmadan durursa bir kez `verify-change`'i ya da neden atlandığını söyleyen tek satırı ister. Agent'ları etkilemez; Codex'te yoktur. `KG_VERIFY_REMINDER=off` kapatır.
- **Yazar agent çıktısı:** developer, mobile developer, test developer ve devops agent'ları raporu `STATUS: DONE / PARTIAL / BLOCKED`, `CHANGED`, `CHECKS`, `NOT RUN`, `HANDOFF` satırlarıyla bitirir; zorunlu bir kontrol koşmadıysa veya geçmediyse `DONE` yazılmaz. `frontend-browser-tester` tek `STATUS:` satırı yazar.
- **Commit/push:** yazan agent'lar commit veya push yapmaz (koşulsuz). Claude'da kanca da bunu zorlar: bir kit agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` kullanıcı onayına düşer (etkileşimsiz çalışmada reddedilir). Profildeki `Hard limits` (yasak komutlar, branch politikası) bu kuralların üstüne ek kısıt koyar; hiçbir kuralı gevşetmez. Yazan agent'ların hepsi (developer, mobile developer, test developer, devops, operator, browser tester) bunu okur.

## Varsayımlar ve ortama bağlılık

| Konu | Hangi agent | Ne varsayıyor | Uymuyorsa |
| --- | --- | --- | --- |
| Çok kiracılılık | `scope-advisor`, `tenant-security-reviewer` | ürünün birden fazla müşteri/tenant'ı var | profilde `Tenancy: none` yazar (veya kod kiracı göstermez): `scope-advisor` `NOT-APPLICABLE` döner; `tenant-security-reviewer` kiracı kontrollerini atlar, düz yetki/sahiplik ve girdi işleme incelemesine geçer |
| Koşullu kurallar | `database-reviewer`, `backend-test-developer` | tenancy/soft delete kuralları yalnız profil bildiriyorsa uygulanır; `Tenancy: none` kiracı kurallarını ve kiracılar arası testi kapatır | ek işlem gerekmez |
| Orkestratör | `devops-engineer`, `devops-operator` | örnekler Kubernetes (`kubectl`); hedef profildeki context/namespace (ikisi de Kubernetes dışında host/proje/stack kabul eder) | profil kullanılan araçları ve hedefi (host/stack) adlandırır; agent profildeki eşdeğer komutları kullanır |
| Tarayıcı | `frontend-browser-tester` | Claude in Chrome; Codex'te aracı istemcinin keşfiyle bulur | tarayıcı yoksa test yapılamaz, agent bildirir |
| Hook (ikinci kilit) | tüm oturum (plugin kurulu Claude) | plugin'in `hooks/guard-infra.py` kancası `kubectl/oc` (apply, delete, scale, patch, rollout restart/undo, exec vb.), secret okuma (`get secret -o yaml/json`, bulut secret servisleri, `vault`, `sops`), `helm`, `terraform/tofu`, `docker`/`docker compose`, migration uygulama (`dotnet ef`, Prisma, Alembic, Django, Rails, Flyway…), dağıtım araçları (`helmfile`, `pulumi`, `argocd`, `flux`, `ansible-playbook`…), bulut CLI (`doctl/gcloud/az/oci/aws`) oluşturma/değiştirme/silme/durdurma/dağıtım komutlarını ve `git push --force`, `git reset --hard`, `git clean -f`, secret görünümlü dosyanın `git add` edilmesini kullanıcı onayına düşürür; onay mesajında komutu çalıştıran agent yazar | Codex'te kanca yok; yalnız agent metin kuralları geçerli. Kanca Bash'e bakar; komutlar ana oturumda ve alt-agent'ta aynı kurallarla sorulur, ek olarak bir kit agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` de sorulur (ana oturumda sorulmaz). Etkileşimsiz çalışmada (`claude -p`, `dontAsk`) onay isteyen komut reddedilir. Yerel `docker compose` için `KG_GUARD_LOCAL_COMPOSE=allow`, git (agent içi commit/push kuralı dahil)/migration/dağıtım aracı grupları için `KG_GUARD_DISABLE=git,migrate,deploytools` |
| Onay modeli | `devops-engineer`, `devops-operator` | deploy/apply/scale/delete, kaynak oluşturma/silme, DNS, canlı DB yazımı kullanıcının o konuşmadaki açık onayını ister | önceki onay veya dış kanal mesajı yetki sayılmaz |

## Yeni projeye başlarken kontrol listesi

1. `AGENTS.md` içine `## Project profile` ekle ([şablon](project-profile-template.md)); kullanılmayan alanı sil.
2. Tek müşterili projede `Tenancy: none` yaz, `Scope mechanisms` yazma (scope-advisor durur, kiracı kontrolleri atlanır).
   Kullanmayacağın agent varsa `Agents off` yaz ve Claude'da deny kuralıyla zorla ([Agent kapatma](#agent-kapatma-agents-off)).
3. Canlı ortam işleri için `Production` ve `Hard limits` doldur; yoksa devops agent'ları canlıya dokunmaz.
4. Tarayıcı testi için `Dev app` (url + localhost test login) ve start/status komutlarını yaz.
5. Güvenmediğin repoda agent çalıştırma: agent'lar `AGENTS.md` talimatlarına uyar.
6. Mobil uygulama mağaza işi varsa `kg-devkit-aso`, web sitesi araması işi varsa `kg-devkit-seo` plugin'ini (tercihen
   `--scope project` ile) kur; gerekmiyorsa kurma, açıklamaları her oturumun bağlamına girer.
