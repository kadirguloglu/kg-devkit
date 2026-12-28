# kg-devkit

Project-agnostic agents, skills and rules for **Claude Code** and **Codex**, including developers, test developers,
reviewers, a scope advisor, App Store and Google Play optimization specialists, web SEO specialists, and release/rollback/live-check/migration skills.
A Claude-only safety hook asks for approval before `kubectl`/`helm`/`terraform`/`docker`/cloud-CLI mutations, database migration applies, secret reads and destructive git commands (best-effort, fail-open without Python).
Nothing project-specific is baked in: each repo describes itself in a `## Project profile` section of its `AGENTS.md`
(see the [template](docs/project-profile-template.md)), and the agents read it first. License: MIT.

Kişisel, projeden bağımsız Claude Code ve Codex agent/skill/kural koleksiyonu (plugin + marketplace). Proje bilgisi
agent'lara gömülmez; her repo `AGENTS.md` içindeki `## Project profile` bölümünü sağlar. Aşağıdaki anlatım Türkçedir.

**Dokümanlar / Docs**
- [Agent gereksinimleri](docs/agent-requirements.md) – her agent'ın okuduğu profil alanları, varsayımları ve profil yokken davranışı (plugin'i incelemeden önce buraya bak / start here when evaluating the plugin).
- [Project profile şablonu](docs/project-profile-template.md) – kendi reponda doldurulacak bölüm.
- [Tasarım kararları ve sınırlar](docs/inventory.md).
- [Değişiklik günlüğü](CHANGELOG.md) – sürüm sürüm kullanıcıya dönük değişiklikler.
- [Mimari analiz raporları](docs/analysis/00-executive-summary.md) – agent/skill/hook incelemesi, bulgular ve uygulama durumu.
- [Proje hazırlık raporu prompt'u](docs/prompts/project-readiness-report.md) – bir projenin kit agent/skill'lerine ne kadar hazır olduğunu (dolu/eksik profil alanı, hangi agent çalışır/durur) raporlatmak için.
- [Project profile üreten prompt](docs/prompts/generate-project-profile.md) – yeni projenin `## Project profile` bölümünü repodan çıkarttırmak için (plugin kuruluysa aynı işi `/kg-devkit:init-profile` yapar; prompt, plugin'siz veya Codex'siz kullanım içindir).

> **Güvenlik notu:** Agent'lar çalıştıkları reponun `AGENTS.md` dosyasını okur ve oradaki talimatlara uyar. Güvenmediğin
> bir repoda kit'i kullanma; `release`, `rollback` ve `devops-operator` canlı sistemi etkileyebilir (hepsi açık onay ister).

## Kurulum

```bash
claude plugin marketplace add kadirguloglu/kg-devkit
claude plugin install kg-devkit@kg-devkit        # çekirdek: geliştirme, inceleme, operasyon, kancalar
claude plugin install kg-devkit-aso@kg-devkit    # isteğe bağlı: App Store / Google Play (ASO) ekibi ve `aso-audit`
claude plugin install kg-devkit-seo@kg-devkit    # isteğe bağlı: web SEO ekibi ve `seo-audit`
```

Her kurulu plugin'in agent/skill açıklamaları her oturumun bağlamına girer (2026-12-04 ölçümü: çekirdek ~2.600, ASO ~960,
SEO ~1.440 token; yeniden ölçülmedi: v1.3.1'e göre ad ve açıklama metni çekirdekte ~%12 uzadı, ASO'da ~%14 ve SEO'da ~%10 kısaldı). ASO ve SEO plugin'lerini yalnız ihtiyaç duyan projelerde kur; proje kapsamlı kurulum için
`claude plugin install <ad>@kg-devkit --scope project`. ASO/SEO plugin'leri tek başına da çalışır; uygulama işini devrettikleri
developer agent'ları ve sonuç satırı kancası çekirdek plugin'dedir. Üç plugin aynı sürümü taşır.

Codex agent/skill'leri ve genel kurallar için repoyu klonla (isteğe bağlı):

```bash
git clone https://github.com/kadirguloglu/kg-devkit ~/kg-devkit && cd ~/kg-devkit
./scripts/install-codex.sh          # agent'lar ~/.codex/agents altına kopya, skill'ler ~/.agents/skills altına symlink
./scripts/install-claude-rules.sh   # ~/.claude/rules altına symlink
```

Skill'ler `/<plugin>:<ad>`, agent'lar `<plugin>:<ad>` olarak görünür; ör. `kg-devkit:database-reviewer`,
`kg-devkit-aso:aso-search-specialist`, `/kg-devkit-aso:aso-audit`, `/kg-devkit-seo:seo-audit` (Codex'te skill: `$<ad>`; Codex kurulumu üç ekibin tamamını içerir). Aynı adlı proje
agent'ı/skill'i plugin'i ezer. Betikler kendilerine ait olmayan dosyaya dokunmaz; `--uninstall` ile kaldırılır. Codex sembolik
bağlı agent TOML'unu yüklemediği için agent'lar kopyalanır: `git pull` sonrası `install-codex.sh`'i yeniden çalıştır (repodan kaldırılmış agent'ların kendi yazdığı kopyalarını da siler).

## İçerik

- **Agent'lar (30):**
  - `kg-devkit` (17): `frontend-developer`, `mobile-developer`, `frontend-browser-tester`, `frontend-test-developer`, `backend-developer`,
    `backend-test-developer`, `database-reviewer`, `devops-engineer`, `devops-operator`,
    `tenant-security-reviewer`, `scope-advisor`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`,
    `performance-reviewer`, `observability-reviewer`, `accessibility-reviewer`, `correctness-reviewer`.
  - `kg-devkit-aso` (5): `aso-search-specialist`, `aso-copy-localization-specialist`,
    `aso-creative-specialist`, `aso-growth-analyst`, `aso-release-reviewer`.
  - `kg-devkit-seo` (8): `seo-technical-specialist`, `seo-keyword-research-specialist`, `seo-content-strategist`,
    `seo-offpage-specialist`, `seo-data-analyst`, `seo-ai-search-specialist`, `seo-local-international-specialist`,
    `seo-release-reviewer`.

  Riskli işler için `devops-operator`, `database-reviewer`,
  `tenant-security-reviewer`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`, `seo-release-reviewer` ve `aso-release-reviewer` `opus`, diğerleri `sonnet` modelini kullanır. `scope-advisor`
  çok kiracılı projeler içindir. Tek müşterili projede profile `Tenancy: none` yazılır: `scope-advisor` `NOT-APPLICABLE` döner,
  `tenant-security-reviewer` kiracı kontrollerini atlar, yetki ve girdi işleme incelemesini sürdürür. Ayrıntı: [agent gereksinimleri](docs/agent-requirements.md).
- **Skill'ler:** yalnız açıkça çağrılanlar `browser-test`, `add-migration`, `release`, `rollback`, `live-check`, `init-profile`, `postmortem`; `verify-change`
  yetki vermediği için model iş bitiminde kendiliğinden de çağırabilir. Reviewer tetikleme profilin `Finish gate` alanından,
  o yoksa kit'in varsayılan tablosundan (`references/finish-gate-default.md`) gelir. `second-opinion` belirsiz bir kararda
  (repo'nun seçtirmediği iki seçenek, iki denemeden sonra hâlâ belirsiz kök neden, geri dönüşü zor değişiklik veya kullanıcı
  isteği) Antigravity CLI'dan (`agy -p`) salt-okuma ikinci görüş alır. İki anahtar gerekir: kullanıcının repo dışındaki onay
  dosyası `~/.config/kg-devkit/second-opinion` (her satır `*` ya da mutlak repo yolu; dosya ve klasörü kullanıcıya ait, başkası yazamaz;
  ortam değişkeni veya proje ayarı bu izni veremez) ve profilde `Second opinion` alanı; biri yoksa kapalıdır. `ask` her çağrıda onay ister, `auto` sormadan gönderir ve sonucu bildirir.
  Profil kapısını skill'in yanındaki betik uygular (`ask` onayını, yani `--confirmed` bayrağını ise model verir; betik onayı
  doğrulayamaz). Betik agy'yi sandbox, süzülmüş ortam değişkenleri ve `deny` kurallarıyla çalıştırır: shell,
  yazma, URL, MCP ve okuma (repodaki secret adlı dosyalar, yok sayılanlar dahil; her `.git` dizini; repo dışını gösteren linkler; ev
  dizinindeki kimlik klasörleri).
  Çağrı sırasında git'in gördüğü bir dosya veya `.git` yapılandırması değişirse yanıtı vermez. Bunlar en iyi çabadır,
  güvenlik sınırı değildir. Soru ve agy'nin okuduğu repo dosyaları Google'a gider; agy bir kez `agy login` ile oturum
  açmış olmalıdır. agy'nin web araması (`search_web`) kuralla kapatılamaz; sorguları da Google'a gider. agy her zaman
  `--remote-control` ile başlar: soru ve yanıt Antigravity panelinde `[kg-devkit second opinion] <sorunun ilk satırı>`
  başlıklı konuşma olarak görünür (agy'nin okuduğu dosya içerikleri dahil). O konuşmayı panelden sürdürmek betiğin
  korumaları (`deny` kuralları, sandbox, süzülmüş ortam, değişiklik kontrolü) dışında çalışır.
- **Kurulum ve olay sonrası:** `/kg-devkit:init-profile` plugin kurulduktan sonra projeyi araştırır, alanları sorar ve `## Project profile`
  bölümünü yazar; istenirse yerleşik incelemenin okuduğu `REVIEW.md`'yi, PR şablonunu ve resmî `security-guidance` plugin'i için
  `.claude/security-patterns.json` başlangıç desenlerini (ve profilde güvenlik kural belgesi varsa `.claude/claude-security-guidance.md` özetini) de üretir (plugin kurmaz, commit atmaz; ayar dosyasına yalnız `Agents off` için ve kullanıcı isterse `permissions.deny` `Agent(...)` kuralı yazar; kit'in kancası dosya
  içeriğine bakmadığı için içerik düzeyinde secret uyarısı bu plugin'den, engelleyici kontrol projenin CI'ından gelir).
  `/kg-devkit:postmortem` hafifletilmiş bir olay için suçlamasız postmortem taslağı yazar: zaman çizelgesi, etki, kök neden ve
  aksiyonlar yalnız kanıttan çıkar, canlı sisteme dokunmaz ([şablon](plugins/kg-devkit/references/postmortem-template.md)).
- **SEO ekibi (`kg-devkit-seo`):** sekiz salt-okuma web SEO agent'ı ve çok aşamalı audit'ler için `seo-audit` skill'i. `seo-release-reviewer` bir diff'i indeksleme gerilemesi (robots/`noindex`, canonical, hreflang, sitemap, redirect, render) için inceler ve `VERDICT` verir; profilin `Finish gate` alanı adlandırırsa zorunlu olur. Agent'lar sayfa çekemez: canlı kanıtı ana oturum [kanıt toplama rehberiyle](plugins/kg-devkit-seo/references/seo-evidence-collection.md) bir kez toplar. `SEO` project profile alanı isteğe bağlıdır; eksik profil çalışmayı engellemez. Ana oturum yalnız ilgili uzmanları seçer, paralel görevleri delege eder ve bulguları backlog'a dönüştürür. ASO app-store listing'lerini, SEO web aramasını kapsar; teknik uygulama mevcut developer agent'larına gider. Kullanım/ayrım ve yetki sınırları için [agent gereksinimleri](docs/agent-requirements.md) ve [SEO rapor sözleşmesi](plugins/kg-devkit-seo/references/seo-report-contract.md).
  Claude örnekleri: `kg-devkit-seo:seo-technical-specialist` ile tek teknik soruyu yönelt; çok alanlı çalışma için `/kg-devkit-seo:seo-audit` çağır. Codex örneği: agent seçicisinden `seo-data-analyst` rolünü seçip ölçüm export'u ve tarih aralığını ver; çok uzmanlı audit'te ana oturuma yalnız ilgili `seo-*` agent'larını paralel görevlendirmesini söyle. SEO agent'ları salt-okumadır (Claude'da araç listesi zorlar; Codex'te sınır talimat düzeyindedir, güvence için oturum `-s read-only` başlatılır); Codex agent tanımları `scripts/build-codex.py` ile üretilir.
- **Kurallar** (`rules/` tek kaynak): `kg-test-discipline`, `kg-documentation-maintenance`, `kg-ops-safety`. Plugin içinde
  `test-discipline`, `docs-maintenance`, `ops-safety` skill'leri olarak gelir (model ilgili dosyalarla çalışırken yükler; Codex'te
  de skill olarak kurulur). İstersen aynı kuralları `~/.claude/rules` altına da bağlayabilirsin (`install-claude-rules.sh`).
- **Güvenlik kancası** (yalnız Claude): `hooks/guard-infra.py`, canlı ortamı değiştiren `kubectl`/`oc`/`helm`/`terraform`/`tofu`
  komutlarını ve secret okumayı (küme, bulut secret servisleri, `vault`, `sops`); `docker`/`docker compose`, migration uygulama
  (`dotnet ef`, Prisma, Alembic, Django, Rails, Flyway…), dağıtım araçları (`helmfile`, `pulumi`, `argocd`, `flux`, `ansible-playbook`…),
  bulut CLI'larının (`doctl`, `gcloud`, `az`, `oci`, `aws`) oluşturma/değiştirme/silme/durdurma/dağıtım komutlarını; ayrıca
  `git push --force`, `git reset --hard`, `git clean -f` ve secret görünümlü dosyanın `git add` edilmesini kullanıcı onayına
  düşürür (bloklamaz; mesajda çalıştıran agent yazar). Bir kit agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert`
  de sorulur: agent'lar commit atmaz, bunu ana oturum yapar. Fiilden önce gelen bayrakları, satır devamını ve `bash -c`/`ssh`/`sudo`
  sarmalayıcılarını çözer; tırnak içindeki metni, `--help` ve `--dry-run=client` komutlarını sormaz. Yalnız Bash komut metnine
  bakar: kabuk kısayolu/fonksiyon, değişken, betik içinde çağrılan komutlar ve MCP araçları görünmez; `python3`/`python` yoksa
  sessizce geçer. Etkileşimsiz çalışmada (`claude -p`, `dontAsk`) onay isteyen komut reddedilir. Ayarlar:
  `KG_GUARD_LOCAL_COMPOSE=allow` (uzak hedefi olmayan `docker compose` sorulmaz), `KG_GUARD_DISABLE=git,migrate,deploytools`
  (adı verilen grupları kapatır; `git` grubu agent içi commit/push kuralını da içerir). Plugin ile birlikte gelir; Codex'te yoktur, orada yalnız agent metin kuralları geçerlidir.
- **Çalışma kaydı** (yalnız Claude): `hooks/agent_run_log.py` her agent çalıştırmasını plugin veri dizinindeki
  `agent-runs.jsonl` dosyasına yazar (yalnız olay, oturum ve agent kimliği/türü, izin modu, zaman ve `VERDICT`/`STATUS` değeri;
  prompt, komut veya rapor metni yok).
  Özet: `python3 <plugin>/hooks/agent_run_log.py --summary ~/.claude/plugins/data/<kg-devkit dizini>`; kapatmak için `KG_AGENT_LOG=off`.
- **Sonuç satırı zorlaması** (yalnız Claude): `hooks/require_outcome.py`, bir reviewer raporunu `VERDICT:` satırı olmadan veya bir
  yazar agent `STATUS:` satırı olmadan bitirirse agent'ı bir kez geri çevirip satırı ister (ikinci durmada karışmaz; satırın
  değerini denetlemez). Kapatmak için `KG_REQUIRE_OUTCOME=off`.
- **Doğrulama hatırlatması** (yalnız Claude): `hooks/verify_reminder.py` (Stop), ana oturum git deposundaki dosyaları
  `Edit`/`Write`/`MultiEdit`/`NotebookEdit` ile değiştirip son `verify-change` çalıştırmasından sonra durursa modelden ya
  `verify-change`'i çalıştırmasını ya da neden çalıştırmadığını tek satırla söylemesini bir kez ister; aynı düzenlemeler için
  tekrarlamaz. Bash ile yapılan değişiklikleri ve alt-agent düzenlemelerini görmez. Kapatmak için `KG_VERIFY_REMINDER=off`.

## Ne işe yarar, ne zaman çalışır

Agent'ları ana oturum görev devrederken veya sen adıyla isteyince çalıştırır; hiçbiri başka agent başlatmaz, commit/push yapmaz.
"Gate" profilin `Finish gate` alanıdır; alan yoksa kit'in varsayılan tablosu geçerlidir. Ayrıntı ve profil alanları: [agent gereksinimleri](docs/agent-requirements.md).

Bir projede kullanılmayacak agent'lar profilin `Agents off` alanıyla kapatılır (ör. `frontend-developer, frontend-test-developer`):
ana oturum ve skill'ler onlara iş vermez. Claude Code'da `.claude/settings.json` içindeki `permissions.deny` girdisi
(`Agent(kg-devkit:<ad>)`) bunu zorlar; agent modelin listesinden de çıkar. Gate'in zorunlu kıldığı reviewer bu yolla
kapatılmaz, önce `Finish gate`'ten çıkarılır. Ayrıntı: [agent kapatma](docs/agent-requirements.md#agent-kapatma-agents-off).

### Çekirdek agent'lar (`kg-devkit`)

| Agent | Ne işe yarar | Ne zaman çalışır |
| --- | --- | --- |
| `backend-developer` | Backend, kalıcılık ve altyapıya yakın uygulama işini yazar | Kapsamlı backend işi devredilince; rutin küçük düzenlemede değil |
| `frontend-developer` | Web arayüzü özelliğini veya frontend altyapısını yazar | Kapsamlı frontend işi devredilince; tek etiket değişikliğinde veya mobilde değil |
| `mobile-developer` | React Native, Flutter veya native iOS/Android özelliğini yazar; imzalama, sürüm ve mağaza gönderimine dokunmaz | Kapsamlı mobil uygulama işi devredilince |
| `backend-test-developer` | Backend regresyon, migration, veri izolasyonu ve (projede varsa) sözleşme düzeyi testlerini yazar | Derlenen bir backend değişikliğinden sonra, uygulayıcının testlerine ek değer katacaksa |
| `frontend-test-developer` | Arayüz regresyon, etkileşim, erişilebilirlik ve yetki testlerini yazar; profil `E2E tests` tanımlıyorsa uçtan uca test de | Derlenen bir arayüz değişikliğinden sonra; e2e yalnız brief isterse |
| `frontend-browser-tester` | Değişen arayüz davranışını Chrome'da elle dener, kusuru adımlarıyla raporlar; kod değiştirmez | `/kg-devkit:browser-test` çağrılınca veya tarayıcı kontrolü istenince |
| `devops-engineer` | Container, orkestrasyon manifesti ve CI dosyalarını yazar; canlı ortamı salt-okuma teşhis eder | Altyapı/CI işi veya canlı ortam teşhisi devredilince |
| `devops-operator` | Yüksek etkili canlı işlemler: secret rotasyonu, topoloji/depolama, maliyeti etkileyen boyutlandırma | Yalnız her adım için açık kullanıcı onayı brief'teyse; yoksa `BLOCKED` döner |
| `database-reviewer` | Şema, migration, indeks, sorgu ve silme değişikliklerini inceler | Böyle bir değişiklik derlendikten sonra, commit'ten önce (varsayılan gate zorunlu kılar) |
| `tenant-security-reviewer` | Kimlik doğrulama, yetki, kiracı/sahip izolasyonu, girdi işleme, secret ve dosya depolama değişikliklerini inceler | Böyle bir değişiklikten sonra, commit'ten önce (varsayılan gate zorunlu kılar) |
| `api-contract-reviewer` | Endpoint, DTO, enum, durum/hata kodu değişikliklerinde kırıcı değişiklik ve backend/frontend sapması arar | API sözleşmesi değişince, commit'ten önce (varsayılan gate zorunlu kılar) |
| `dependency-supply-chain-reviewer` | Yeni/güncellenen paket, lockfile ve CI action değişikliklerini lisans, zafiyet ve tedarik zinciri riski için inceler | Manifest, lockfile veya CI action sürümü değişince (varsayılan gate zorunlu kılar) |
| `performance-reviewer` | Sıcak yol, async/IO, önbellek, payload ve bundle büyümesini inceler | Tavsiye: yalnız gate adlandırırsa veya sen isteyince |
| `observability-reviewer` | Log, metrik, trace, sağlık kontrolü ve hata yönetimini; log'a sızan kişisel veri/secret'ı inceler | Tavsiye: yalnız gate adlandırırsa veya sen isteyince |
| `accessibility-reviewer` | Web ve mobil arayüz değişikliğinde erişilebilirliği inceler (profil yoksa WCAG 2.2 AA) | Tavsiye: yalnız gate adlandırırsa veya sen isteyince |
| `correctness-reviewer` | Değişikliği beyan edilen amaca ve kabul ölçütlerine karşı ölçer; amaç verilmezse `NEEDS: intent` döner | Tavsiye: yalnız gate adlandırırsa veya sen isteyince |
| `scope-advisor` | İstenen davranış genel mi, müşteriye özel ayar/bayrak mı olmalı sorusunu hazırlar | Yalnız profilde `Scope mechanisms` varsa ve istek bir limit, varsayılan, kural veya izin değiştiriyorsa |

### ASO ve SEO agent'ları (isteğe bağlı plugin'ler; hepsi salt-okuma)

| Agent | Ne işe yarar | Ne zaman çalışır |
| --- | --- | --- |
| `aso-search-specialist` | Mağaza arama niyeti, anahtar kelime → alan eşlemesi, rakip listelemeler | `aso-audit` içinde ilk adım veya tek arama sorusunda |
| `aso-copy-localization-specialist` | Mağaza metni ve ekran görüntüsü başlıkları, yerelleştirme | Yeni listeleme veya metin yenilemede |
| `aso-creative-specialist` | İkon, ekran görüntüsü ve önizleme videosu incelemesi, tasarımcı brief'i | Görsel denetim veya A/B varyantı gerekince |
| `aso-growth-analyst` | Görünürlük, mağaza dönüşümü, aktivasyon hunisi; deney planı ve yorumu | Ölçüm verisi verilip huni teşhisi veya test kararı istenince |
| `aso-release-reviewer` | Mağaza listeleme değişikliğinin yayın öncesi bağımsız incelemesi | Yayından önce; gate adlandırırsa zorunlu |
| `seo-technical-specialist` | Tarama, indeksleme, render, performans, yapısal veri | Sınırlı bir teknik SEO sorusu veya denetimde |
| `seo-keyword-research-specialist` | Niyet odaklı anahtar kelime haritası, kümeler, içerik boşlukları | Anahtar kelime keşfi veya yamyamlaşma incelemesinde |
| `seo-content-strategist` | Sayfa içeriği, metadata, başlıklar, iç bağlantı; içerik brief'i | Sayfa içi optimizasyon veya editoryal planlamada |
| `seo-offpage-specialist` | Backlink, referans ve marka anması kanıtı; kurallara uygun dijital PR | Bağlantı profili veya rakip bağlantı boşluğu incelemesinde |
| `seo-data-analyst` | Search Console / GA4 dışa aktarımlarında KPI, segment, anomali, deney sonucu | Veri ve tarih aralığı verilip performans teşhisi istenince |
| `seo-ai-search-specialist` | AI destekli arama deneyimlerinde marka/içerik temsili ve atıf fırsatları | AI Overviews, AI Mode veya LLM atıfları kapsamdaysa |
| `seo-local-international-specialist` | Yerel görünürlük, hreflang, çok dilli/çok bölgeli hedefleme | Proje coğrafi pazar veya dile hizmet ediyorsa; yoksa `NOT-APPLICABLE` |
| `seo-release-reviewer` | Web sitesi diff'inde indeksleme gerilemesi (robots, noindex, canonical, hreflang, sitemap, redirect) | Commit/yayın öncesi; gate adlandırırsa zorunlu |

### Skill'ler

| Skill | Ne işe yarar | Ne zaman çalışır |
| --- | --- | --- |
| `init-profile` | Projeyi araştırır, sorar, `## Project profile` yazar; istenirse `REVIEW.md`, PR şablonu ve güvenlik desenleri | Yalnız sen `/kg-devkit:init-profile` çağırınca (kurulumdan sonra bir kez) |
| `verify-change` | Biten değişikliğin diff'ini okur, en küçük anlamlı doğrulamayı koşar, gate'in istediği reviewer'ları çağırır | Model iş bitiminde çağırabilir ama pratikte çoğunlukla sen isteyince; atlanırsa `verify_reminder.py` bir kez hatırlatır |
| `add-migration` | Biten model değişikliği için migration oluşturur ve inceletir | Yalnız sen `/kg-devkit:add-migration` çağırınca |
| `browser-test` | Değişen arayüzü `frontend-browser-tester` ile Chrome'da dener | Yalnız sen `/kg-devkit:browser-test` çağırınca |
| `release` | Changelog, odaklı kontroller, risk bazlı inceleme, commit ve push; `deploy` ile tam test ve dağıtım | Yalnız sen `/kg-devkit:release` çağırınca |
| `live-check` | Canlı ortamın salt-okuma sağlık kontrolü (pod, restart, sertifika, DNS, hata) | Yalnız sen `/kg-devkit:live-check` çağırınca |
| `rollback` | Şema uyumunu denetleyip önceki image'a geri alma planı; onayla uygular | Yalnız sen `/kg-devkit:rollback` çağırınca |
| `postmortem` | Hafifletilmiş olay için kanıta dayalı, suçlamasız postmortem taslağı | Yalnız sen `/kg-devkit:postmortem` çağırınca (olay bittikten sonra) |
| `second-opinion` | Antigravity CLI'dan salt-okuma ikinci görüş | Model gerçekten belirsiz kararda; yalnız profil alanı ve senin onay dosyan izin veriyorsa |
| `test-discipline` | Test yazma/çalıştırma kuralları | Model test dosyalarıyla çalışırken kendiliğinden yükler |
| `docs-maintenance` | Doküman düzenleme kuralları | Model doküman dosyalarıyla çalışırken kendiliğinden yükler |
| `ops-safety` | Dağıtım, container, CI ve canlı komut güvenlik kuralları | Model altyapı dosyalarıyla veya komutlarıyla çalışırken kendiliğinden yükler |
| `aso-audit` (`kg-devkit-aso`) | Çok alanlı mağaza listeleme denetimi; uzmanları sırayla seçer, backlog çıkarır | Çok alanlı ASO işinde; model veya sen çağırınca |
| `seo-audit` (`kg-devkit-seo`) | Çok alanlı web SEO denetimi; ilgili uzmanları seçer, backlog çıkarır | Çok alanlı SEO işinde; model veya sen çağırınca |

### Kancalar (yalnız Claude Code, çekirdek plugin ile gelir)

| Kanca | Ne işe yarar | Ne zaman çalışır |
| --- | --- | --- |
| `guard-infra.py` | Canlıyı değiştiren, secret okuyan, migration/dağıtım aracı çalıştıran ve yıkıcı git komutlarını onaya düşürür | Her Bash komutundan önce (`PreToolUse`) |
| `verify_reminder.py` | Kaynak değişti ama `verify-change` çalışmadıysa hatırlatır | Ana oturum biterken (`Stop`) |
| `require_outcome.py` | Raporu `VERDICT:`/`STATUS:` satırı taşımayan agent'ı bir kez geri çevirir | Her kit agent'ı biterken (`SubagentStop`) |
| `agent_run_log.py` | Agent çalışmalarını ve sonuçlarını yerel `agent-runs.jsonl` dosyasına yazar (rapor metni kaydedilmez) | Her agent başlarken ve biterken (`SubagentStart`/`SubagentStop`) |

### Diğer parçalar

| Parça | Ne işe yarar | Ne zaman kullanılır |
| --- | --- | --- |
| `Project profile` (`AGENTS.md`) | Projenin komutlarını, yollarını, kurallarını ve sınırlarını agent'lara verir | Agent'lar ve iş akışı skill'leri işe başlarken okur (kural skill'leri okumaz) |
| `references/finish-gate-default.md` | Hangi değişikliğin hangi reviewer'ı zorunlu kıldığının varsayılan tablosu | Profilde `Finish gate` yoksa `verify-change`, `release`, `add-migration` okur |
| `references/review-packet.md` | Reviewer'lara verilecek kanıt paketinin biçimi | Reviewer çağrılmadan önce bir kez hazırlanır |
| `references/postmortem-template.md` | Postmortem belge şablonu | `postmortem` skill'i doldurur |
| ASO/SEO rapor sözleşmeleri ve kanıt toplama rehberleri | Uzman raporlarının ortak biçimi; canlı kanıtın nasıl toplanacağı | Rapor sözleşmesini uzman agent'lar ve audit skill'leri, kanıt toplama rehberini yalnız `aso-audit` / `seo-audit` (ana oturum) okur |
| `rules/*.md` | Üç disiplin skill'inin tek kaynağı | `build-codex.py` skill'lere çevirir; istenirse `~/.claude/rules` altına bağlanır |
| `codex/` ve `install-codex.sh` | Aynı agent ve skill'lerin Codex dağıtımı | Codex kullanıyorsan kurulumda ve her `git pull` sonrası |
| Davranış testleri (`plugins/*/evals/`) | Agent/skill davranışını gerçek model çağrısıyla sınar | Elle veya `eval.yml` işiyle, sürüm adayında (ücretli) |
| CI (`check.yml`, `eval.yml`, `bump-version.yml`) | Lint, testler, manifest doğrulama; elle tetiklenen eval; otomatik sürüm artışı | Her PR ve `main` push'unda; eval yalnız elle |
| Bakım agent'ları (`kit-agent-linter`, `kit-doc-sync`, `kit-prompt-sync`, `kit-release-notes`) | Bu reponun agent, doküman, prompt ve sürüm notu tutarlılığını denetler | Yalnız bu repo geliştirilirken; yerel `Stop` kancası hatırlatır |

## App Store ve Google Play optimizasyonu

Bu ekip `kg-devkit-aso` plugin'indedir (`claude plugin install kg-devkit-aso@kg-devkit`).

`aso-search-specialist` pazar ve mağaza alanı bazında
arama haritası çıkarır. `aso-copy-localization-specialist` alan başına karakter sayısıyla yerelleştirilmiş metin taslakları,
`aso-creative-specialist` görsel brief ve varyant hipotezleri, `aso-growth-analyst` metrik tanımları ve deney planı verir.
`aso-release-reviewer` hazırlanan mağaza metinlerini, görselleri ve ilgili ölçüm kanıtını bağımsız inceler.

Kapsamlı denetim veya listeleme yenilemesi için `/kg-devkit-aso:aso-audit` kullan: ana oturum gerekirse mevcut ve rakip
listelemeleri [kanıt toplama rehberiyle](plugins/kg-devkit-aso/references/aso-evidence-collection.md) bir kez toplar, uzmanları
bağımlılık sırasıyla (önce arama, sonra metin ve görsel paralel, en son reviewer) çağırır; kapsamı, öncelikleri ve birleştirmeyi kendisi
yapar. Tek görevde ilgili uzman doğrudan çağrılır. İsteğe bağlı `ASO` profil alanını
veya çağrıyla paylaşılan kanıtı kullan. Mağaza konsolu çıktıları ve güncel resmî belge bölümleri dosya olarak verilebilir.
Beş rol de salt-okuma çalışır (Codex'te talimat düzeyinde). Ortak kanıt, huni, deney ve güvenlik kuralları ile tarihli mağaza gerçekleri [ASO rapor sözleşmesindedir](plugins/kg-devkit-aso/references/aso-report-contract.md). ASO incelemesi isteğe bağlıdır ve mevcut mobil kod, QA ve yayın sorumlulukları ilgili ekiplerdedir.

Claude Code ana oturumundan `kg-devkit-aso:<ad>` adlı alt agent'ı çağırmasını iste. Codex'te `./scripts/install-codex.sh`
ile kurulumdan sonra ana oturumda yalnız `<ad>` kullan. Örnek istemlerdeki dosya yollarını kendi projene göre değiştir.

- Claude Code — `kg-devkit-aso:aso-copy-localization-specialist` ile TR/tr-TR için App Store ve Google Play mağaza metni taslağı hazırla.
  Mevcut metin, arama bulguları, doğrulanmış özellikler ve resmî alan sınırları `docs/aso/brief.md` dosyasında.
- Codex — `aso-release-reviewer` ile TR/tr-TR iOS ve Android mağaza taslaklarını incele. Metin ve değişen görseller
  `docs/aso/listing-draft.md` dosyasında, teklif başlatma olayı kanıtı `docs/aso/events.md` dosyasında.

## Sürümleme

`main`'e her push'ta GitHub Actions (`bump-version.yml`) `plugins/*/.claude-plugin/plugin.json` içindeki ortak sürümü artırır,
`CHANGELOG.md`'deki ilk `## Yayınlanmadı` başlığını `## X.Y.Z – tarih (#PR)` yapar ve `chore(release): vX.Y.Z` commit'i atar.
Bu yüzden PR'lar notlarını `## Yayınlanmadı` başlığı altına yazar. Varsayılan **patch**; merge/commit mesajına `[minor]` veya `[major]` yazarsan o seviye artar.
Güncel sürüm için `plugin.json`'a bak; README'ye sürüm yazılmaz.

## Geliştirme

Tek kaynak Claude tarafıdır. Plugin dağıtımı `codex/`, bu reponun bakım araçları `.codex/` altında üretilir;
üretilen dosyalar elle düzenlenmez. Python 3.11+ yeterlidir; dönüşüm betikleri ek paket gerektirmez.

```bash
python3 scripts/build-codex.py            # kural skill'lerini, codex/ ve .codex/ çıktılarını güncelle
python3 scripts/build-codex.py --check    # üretilen dosyaların güncelliğini denetle
python3 scripts/test_guard_infra.py       # kanca testleri (kurallar, uçtan uca, süre sınırı, çalışma kaydı, sonuç satırı, handback raporu)
python3 scripts/lint_plugin.py            # agent/skill mekanik kuralları
python3 scripts/test_sync_claude_codex.py # bakım dönüşümü ve kanca testleri
python3 scripts/test_kit_review_gate.py   # repo bakım kancası (oturum ve pull/merge davranışı)
python3 scripts/test_bump_version.py      # sürüm betiği (ortak sürüm, CHANGELOG başlığı)
python3 scripts/test_verify_reminder.py   # Stop kancası (doğrulama hatırlatması)
python3 scripts/test_second_opinion.py    # ikinci görüş betiği (sahte agy ile profil kapısı ve salt-okuma çağrı)
claude plugin validate --strict . && for p in plugins/*; do claude plugin validate --strict "$p"; done
claude plugin eval plugins/kg-devkit --trust-plugin --allow-tools Bash --runs 1 --no-publish   # davranış testleri (ücretli, elle)
claude plugin eval plugins/kg-devkit-seo --trust-plugin --runs 1 --no-publish                   # SEO davranış testleri (ücretli, elle)
claude plugin eval plugins/kg-devkit-aso --trust-plugin --runs 1 --no-publish                   # ASO davranış testleri (ücretli, elle)
```

Bu repoyu geliştirirken dört bakım agent'ı kullanılır: `kit-doc-sync`, `kit-agent-linter`, `kit-release-notes`,
`kit-prompt-sync`. Kaynakları `.claude/agents/`, Codex karşılıkları `.codex/agents/*.toml` altındadır.
Claude'un `sonnet`/`opus` model adları Codex'e taşınmaz; Codex agent'ları oturumun modelini devralır. İlk üçü
`read-only`, yalnız iki profil prompt'unu güncelleyebilen `kit-prompt-sync` ise `workspace-write` taşır; Codex alt-agent'ı
ana oturumun sandbox'ını devraldığı için bu alan güvence değildir, sınır talimatta korunur.
Bakım araçları yalnız bu repo içindir; `install-codex.sh` bunları global olarak kurmaz ve tüketici projelerin
`Project profile` alanlarına yeni bir gereksinim eklenmez.

Yalnız `.claude` değişikliklerini aktarmak veya düzenlerken otomatik izlemek için:

```bash
python3 scripts/sync-claude-codex.py         # .claude → .codex
python3 scripts/sync-claude-codex.py --check # güncel değilse hata koduyla çıkar; dosya yazmaz
python3 scripts/sync-claude-codex.py --watch # 1 saniyede bir kontrol eder; Ctrl+C ile durur
```

Betik mevcut agent metadata'sını, `.claude/settings.json` içindeki kanca tanımlarını ve bakım kancasını çevirir.
Her Claude özelliği için genel dönüştürücü değildir: desteklenmeyen yeni dosya türü veya ayarda hata verir.
`.codex/.claude-sync.json` kaynak ve çıktı özetlerini izler; özel Codex dosyaları korunur, elle değiştirilmiş
üretilen dosyada çakışma bildirilir. Değişiklikleri kaynak `.claude` dosyasında yapıp yeniden üret.

Claude'da `.claude/settings.json`, Codex'te üretilen `.codex/hooks.json` yerel `Stop` kancasını kaydeder.
Codex kancası `.codex/hooks/kit-review-gate.py` dosyasını çalıştırır. Kit kaynakları değiştiğinde ilgili bakım
agent'larının çalıştırılmasını ister; changelog güncellenmeden kaynak değişirse `kit-release-notes` da istenir.
Bu bir hatırlatıcıdır; agent'ların çalıştığını veya `PASS` verdiğini kendi başına kanıtlamaz.
Codex'te proje ve kanca için normal güven arayüzündeki onay gerekir; dönüşüm betiği güven kaydı yazmaz.
Yerel agent keşfi veya `Stop` kancası desteği olmayan eski istemcilerde aynı çalışma davranışı garanti edilmez.

CI (`.github/workflows/check.yml`) üretilen dosyaların güncelliğini, dönüşüm/kanca testlerini, agent/skill lint'ini ve manifestleri (`--strict`) doğrular.
Davranış testleri ücretli olduğu için ayrı ve elle tetiklenen bir iştedir (`.github/workflows/eval.yml`, `ANTHROPIC_API_KEY` secret'ı ister):
plugin, vaka, eşik (`--threshold`), maliyet tavanı (`--max-cost-usd`) ve plugin'siz taban çizgisi (`with-without`, Δ) girdi olarak verilir; sürüm adayında koşulur.
Kullanım ölçümü: agent çalışmaları `agent-runs.jsonl` kaydından (`agent_run_log.py --summary`), skill'lerin bağlam maliyeti ve çağrı sıklığı
Claude Code'un yerleşik `/skill-doctor` komutundan okunur; çağrılmayan parça kaldırma adayıdır ([ölçüm döngüsü](docs/inventory.md#ölçüm-döngüsü)).
Tasarım kararları ve bilinen sınırlar: [docs/inventory.md](docs/inventory.md).
