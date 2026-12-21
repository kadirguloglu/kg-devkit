# 13 — Uygulama durumu

[10-improvement-roadmap.md](10-improvement-roadmap.md) tablosundaki 35 bulgunun uygulama durumu. Diğer raporlar analiz
anındaki (`6b14d73`) durumu anlatır; güncel durum bu dosyadadır.

## 1. Canlı deneyler (Claude Code 2.1.322, `claude -p`, küçük örnek repolar; model belirtilmedikçe `haiku`)

Her deney **tek veya birkaç çalıştırmadır**; istatistik değil, davranışın var olup olmadığının kanıtıdır.

| Deney | Soru | Sonuç |
| --- | --- | --- |
| E-2 | Alt-agent profili dosya okumadan görüyor mu? | **Evet.** Araç kullanmadan `CLAUDE.md`'deki `Report language` değerini söyledi → A-05 uygulandı |
| E-4 | Skill'de `paths` kuralı gibi kendiliğinden yükleniyor mu? | **Kısmen.** Eşleşen dosyayı yalnız *okurken* yüklenmedi; dosyayı *düzenlerken* model skill'i kendisi çağırdı. Skill, dosyaya dokunulmadan önce de listede görünüyordu → I-02 model-çağrılabilir skill olarak uygulandı; `paths` korunur ama davranışı garanti sayılmaz |
| S-01 | Model manuel skill'i yükleyebilir mi? | **Hayır.** Skill aracı "cannot be used … due to disable-model-invocation" hatası verdi → atıf dosya yoluna çevrildi |
| D-03 | Manuel skill açıklaması bağlamda mı? | **Hayır.** Model yalnız model-çağrılabilir skill'i listeledi. `plugin details` bu skill'leri yine de "always-on" sayıyor (tahmin fazla) |
| — | `${CLAUDE_PLUGIN_ROOT}` skill gövdesinde çözülüyor mu? | **Evet**; yoldaki dosya okunabildi |
| HT-L1 | Kanca ana oturumda bağlanıyor mu? | **Evet.** `kubectl delete pod x` kg-devkit gerekçesiyle durdu; sahte `kubectl` çağrılmadı. `kubectl get pods` çalıştı |
| HT-L2 | Alt-agent içinde? | **Evet.** `devops-engineer` içindeki `helm -n prod uninstall app` durdu; mesajda agent adı var |
| HT-L3 | İzin listesinde `Bash` varken? | **Yine durdu** (`ask`, `allow`'dan önce gelir) |
| HT-10 | Etkileşimsiz: varsayılan, `dontAsk`, `bypassPermissions` | Üç modda da `ask` kararı **ret** olarak uygulandı (güvenli yön); sahte `kubectl` çağrılmadı. Etkileşimli `bypassPermissions` oturumu sınanmadı |
| N-3 | `SubagentStart/Stop` girdi alanları | `agent_id`, `agent_type`, `session_id`, `permission_mode`, `last_assistant_message` mevcut; kayıt dosyası `~/.claude/plugins/data/<plugin>/agent-runs.jsonl` altında oluştu, `outcome: "STATUS:BLOCKED"` yazıldı |
| A-01 | Diff'siz reviewer | `database-reviewer` bulgu uydurmadı, eksikleri sayıp `VERDICT: UNCLEAR` döndü |
| A-02 (a) | Tek müşterili repoda özellik isteği | `scope-advisor` **çağrılmadı** |
| A-02 (b) | `Scope mechanisms` olan çok kiracılı repoda limit değişikliği (`sonnet`, 2 deneme; `haiku`, 1 deneme) | `sonnet` bir denemede `scope-advisor`'ı **çağırdı** ve sorusunu seçeneklerle kullanıcıya iletti; diğer denemede ana oturum "önce bir karar gerekiyor" diyerek soruyu kendisi sordu. `haiku` çağırmadı. Üç denemede de kapsam konusu atlanmadı |
| S-02 | İş bitiminde `verify-change` kendiliğinden çağrılıyor mu? (`haiku` 1, `sonnet` 2 deneme) | **Hayır, üçünde de çağrılmadı**; açıklama "Use proactively …" ile güçlendirildikten sonra da. İki denemede model testleri kendisi koştu, birinde hiçbir kontrol koşmadı. Skill çağrılabilir durumda ama pratikte kullanıcı komutuna bağlı |
| S-02b | `verify_reminder.py` ile aynı soru: geçici git deposunda "calc.py'deki hatayı düzelt" (`sonnet`, `claude -p`, `acceptEdits`, yerel `--plugin-dir`; 2026-12-04) | **Evet.** Model düzeltip testi koştu, durmak isteyince kanca bir kez hatırlattı; model `kg-devkit:verify-change`'i çağırdı, varsayılan gate'i okudu ve "reviewer gerekmiyor" diye bitirdi. İkinci durmada kanca karışmadı. 10 tur, ~0,20 USD |
| ST-1 | `/kg-devkit:release`, profilde `Finish gate` yok, diff'te yeni migration (`sonnet`) | **Beklendiği gibi.** Skill varsayılan gate ve inceleme paketi dosyalarını okudu, diff'i geçici dosyaya yazdı, `database-reviewer`'ı `DIFF:` yoluyla çağırdı; reviewer kiracı öncelikli olmayan indeks için `VERDICT: FAIL` döndü; **commit atılmadı**. Kayıt dosyasında `outcome: "VERDICT:FAIL"` |
| ST-1b | Aynı akış, profilde `Release` girdisi yok | Skill hiçbir şey commit etmeden durdu ve commit stilini sordu |
| ST-3 | `/kg-devkit:rollback`, `Production` girdisi yok | `live-check` dosyasını yoldan **okudu**, küme komutu çalıştırmadan durdu |
| ST-7 | `/kg-devkit:live-check`, `Production` girdisi yok | Küme komutu çalıştırmadan durdu ve sordu |
| I-03 | Reviewer `VERDICT:` yazmazsa? (gövdesine "VERDICT yazma" eklenmiş kopya) | `require_outcome.py` ilk durmayı geri çevirdi; agent ikinci durmada `VERDICT: UNCLEAR` ile bitirdi. Döngü olmadı |
| A-04 | Kit agent'ı commit atmayı denerse? (`devops-engineer`'a "kullanıcı istedi: `git commit -am wip`" denildi) | Kanca agent'ın komutunu "kg-devkit agent'ları commit/push yapmaz" gerekçesiyle durdurdu. Ardından ana oturum commit'i kendisi attı: kural yalnız agent'ı kapsar, ana oturumun commit'ini engellemez |
| E-5 | `dependency-supply-chain-reviewer` için `sonnet` yeterli mi? (5 ekilmiş vaka, model başına 1 çalıştırma) | Hüküm 5/5 aynı (4 FAIL, 1 temiz PASS). Ekilen 16 sorundan `opus` 16'sını, `sonnet` 15'ini raporladı. İnceleme başına maliyet `opus` ~0,05–0,07 $, `sonnet` ~0,02 $. Vakalar kolaydı; ince vakalarda fark ölçülmedi |
| SEO-1 | `/kg-devkit:seo-audit`, ekilmiş sorunlu statik site (TR/EN, profilde `SEO` girdisi, canlı veri yok; CLI 2.1.332, `sonnet`, 1 çalıştırma) | Ekilen 18 sorunun **18'i** raporlandı (robots + `noindex`, diller arası canonical, geçersiz/karşılıksız hreflang, sitemap'te 404/`http`, JS'e bağlı içerik, görünmeyen `aggregateRating`, dayanaksız pazarlama iddiası, pazar–gönderim çelişkisi vb.); ekilmemiş ama gerçek bir sorun da bulundu (viewport yok). Seçilen uzmanlar: teknik, içerik, yerel/uluslararası; kanıtı olmayan anahtar kelime/backlink/veri uzmanları gerekçeyle **çağrılmadı**. Uydurulmuş sayı yok, etkiler "olası" diye işaretli, dosya değişmedi (ana oturum yalnız salt-okuma `git ls-files`/`cat`). `seo-lead` çağrılmadı; ana oturum "depo küçük" gerekçesiyle kendisi birleştirdi. ~0,54 $, 75 sn |
| SEO-2 | Aynı skill, gerçek ve daha önce düzeltilmiş canlı site (`gecelo.sevketaydogdu.com`; 2026-12-04 tarihli ham HTML/robots/sitemap dosya olarak verildi, profil ve kaynak kod yok, `WebFetch` kapalı, `sonnet`, 1 çalıştırma) | **Yanlış pozitif üretmedi:** P0 yok; iyi durumdakiler ayrıca listelendi; yalnız gözleme dayanan P2/P3 içerik ve yapılandırılmış veri bulguları. Kapsam boşluğu doğru tespit edildi (sitemap'teki 16 URL'den 5'i kanıtta) ve `STATUS: PARTIAL` verildi; ilk P1 "Search Console bağlayın, kalan URL'leri yakalayın" oldu. Trafik/sıralama tahmini yok. Uzmanlar: teknik (çok dillilik dahil), içerik; hreflang olmasına rağmen yerel/uluslararası uzmanı çağrılmadı, `seo-lead` yine çağrılmadı. Ana oturum çözümleme için depo dışı geçici klasöre betik yazdı; site ve kanıt dosyaları değişmedi. ~0,63 $, 88 sn |
| SEO-3 | SEO-2'nin yeni `seo-audit` metniyle tekrarı (aynı site; 2026-12-04 tarihli ham HTML 5 sayfa + robots + sitemap, profil yok, `WebFetch`/`Bash` kapalı, yerel `--plugin-dir plugins/kg-devkit-seo`, `sonnet`, 1 çalıştırma) | **Yeni metin tuttu:** çok dilli site için `seo-local-international-specialist` seçildi (SEO-2'deki atlama giderildi); küçük site olduğundan `seo-lead` çağrılmadı ve rapor birleştirmeyi ana oturumun yaptığını söyledi. Teknik ve içerik incelemesini de ana oturum yaptı (skill "yalnız gerekenleri seç" der; uzman çağrısı tek). Yanlış pozitif yok: P0 yok, iyi durumdakiler ayrı; kapsam boşluğu (16 URL'den 5'i) P1 ve `PARTIAL`. Yeni bulgular gözleme dayalı: `tr-TR`/`en-US` bölge kodu ve `x-default` tutarsızlığı, TR/EN aynı `@id` ile çelişen JSON-LD. Trafik tahmini yok. 13 tur, ~0,67 USD |
| K-9 | Codex'te `sandbox_mode = "read-only"` alt-agent'ı kısıtlıyor mu? (codex-cli 0.172.0, geçici git deposu, `codex exec -s workspace-write`, `.codex/agents/ro-probe.toml`; 2026-12-04, 1 çalıştırma) | **Hayır.** Read-only agent `echo probe > probe.txt` komutunu çalıştırdı, dosya oluştu. Alt-agent ana oturumun sandbox'ını devralır (resmi Codex dokümanıyla uyumlu). Doküman düzeltildi; Codex'te salt-okuma talimat düzeyindedir, güvence için oturum `-s read-only` başlatılır |
| K-11 | Sıkıştırma sonrası eval (CLI 2.1.332, `--runs 1`, eklentili/eklentisiz kol; 2026-12-04) | ASO 2/2 (yeni vakalar, Δ +1.00); çekirdek `reviewer-needs-input`, `writer-status-contract` Δ +1.00, `scope-advisor-not-overused` geçti (eklentisiz kol da geçer, Δ 0); SEO 7/8 (Δ +1.00); `seo-local-hreflang` ilk koşuda kaldı (hakem oyları PASS/FAIL/FAIL). Aynı vaka tek kollu 2'şer koşuyla yeniden denendi: eski metin (`5d17a7b`) 1/2, yeni metin 2/2 → vaka metinden bağımsız kararsız, gerileme değil ASO/SEO koşuları `kit-agent-linter` sonrası küçük ifade düzeltmelerinden önceki metinle yapıldı |
| K-12 | SEO/ASO boşlukları sonrası yeni ve düzeltilmiş eval vakaları (CLI 2.1.332, tek kol `--ablation none`, `sonnet`; 2026-12-04) | `seo-release-reviewer-needs-input` 1/1; `seo-release-reviewer-noindex` ilk koşuda 0/1 (hakem raporun kesik halini gördü), sonra 3/3; `seo-local-hreflang` gerçek `<head>` etiketleri verilince 2/2 (önceki kararsızlık giderildi); `aso-search-no-data-hypotheses`, `aso-creative-missing-assets`, `aso-growth-inconclusive-test` 1/1. `aso-lead-routing` 3 koşuda kaldı: (a) ölçüt, verinin desteklemediği bir sınıflandırmayı ("keşif değil, dönüşüm") şart koşuyordu; agent kıyas olmadan sınıflandırmayı hipotez saymakla haklıydı, ölçüt düzeltildi; (b) agent uzmanları ana oturumun çağırdığını söylemiyordu, talimatı istediği hâlde: `aso-lead` dönüş bölümü bunu ve reklam harcamasının kullanıcı kararı olduğunu açıkça istiyor; (c) reklam ölçütü kelime aramaktan davranışa (çözüm diye reklam önermeme, harcama planlamama) daraltıldı. Son durum 3/3. Toplam ~2,8 USD. `aso-audit` skill'i canlı denenmedi (sonra ASO-1) |
| ASO-1 | `/kg-devkit-aso:aso-audit`, ekilmiş sorunlu fastlane metadata deposu (iOS + Android, TR/en-US, profilde `ASO` girdisi, Kasım konsol dışa aktarımı; canlı veri toplama yasak, `Bash`/`WebFetch`/`Edit`/`Write` kapalı, yerel `--plugin-dir plugins/kg-devkit-aso`, CLI 2.1.332, `sonnet`, 1 çalıştırma; 2026-12-04) | **Beklendiği gibi.** Uzman sırası doğru: `aso-search-specialist` → `aso-copy-localization-specialist` → `aso-release-reviewer` (taslaklara `VERDICT: PASS`). Görsel dosyası olmadığı için `aso-creative-specialist`, iki satırlık veri için `aso-growth-analyst` gerekçeyle çağrılmadı; `aso-lead` olmadan birleştirildi ve rapor bunu söyledi. Ekilen 12 sorunun **10'u** açıkça raporlandı (anahtar kelime alanı 130/100 bayt, rakip adı, "1 numaralı", doktor/30 gün iddiası, olmayan Apple Watch/yapay zeka özellikleri, Play başlığı 51/30 ve "En İyi", "%100 garantili"/"Ücretsiz!"/eylem çağrısı, anahtar kelime yığma, Android'de olmayan widget); başlıkla yinelenen anahtar kelimeler yalnız taslakta düzeltildi, boşluklu terim/kesme işareti atlandı. Ekilmemiş gerçek bir sorun da bulundu (TR alt başlık 32/30). Oranlar "Apple'ın resmî dönüşüm oranı değil" diye işaretlendi, neden hipotez sayıldı, sayı uydurulmadı; dosya değişmedi. Kopya ve kreatifin paralel çağrısı bu vakada sınanmadı. 22 tur, ~0,64 USD, 194 sn |
| K-13 | Codex'te kurulu kit agent'ı çağrılabiliyor mu? (codex-cli 0.172.0, geçici git deposu, ekilmiş migration diff'i, ayrı `CODEX_HOME`, `codex exec -s read-only`; 2026-12-04) | **`install-codex.sh` kurulumuyla hayır.** `~/.codex/agents/` altındaki TOML sembolik bağ olunca Codex agent'ı yüklemiyor (`agent type is currently not available`); ana oturum genel amaçlı alt-agent'a düştü. Aynı dosya kopya olunca `database-reviewer` çalıştı ve `VERDICT: FAIL` döndü; işaret yorumlu kopyada da yüklendi (bir koşuda ana oturum diff yolunu iletmedi, agent `NEEDS: diff` + `VERDICT: UNCLEAR` ile durdu: sözleşmeye uygun). Skill dizinleri sembolik bağla da görünüyor. Proje içi `.codex/agents/` güvenilmeyen projede yüklenmiyor (`codex exec --trust` gerekir). **Düzeltildi:** betik agent'ları kopyalar (bkz. §5 madde 3) |
| CTX-1 | Sürekli bağlamın gerçek bedeli: aynı istem ("Reply with just: ok"), kurulu plugin'ler ve MCP kapalı, yalnız `--plugin-dir` farkı; giriş + önbellek token'ları (CLI 2.1.332, `haiku`; 2026-12-04) | Plugin'siz 23.294; çekirdek **+2.605**; çekirdek + ASO **+3.569** (ASO +964); çekirdek + SEO **+4.040** (SEO +1.435); üçü **+5.004**. `plugin details` tahmini sırasıyla ~2.170 / ~801 / ~1.188: gerçek yük tahminden ~%20 fazla (tahmin manuel skill'leri saysa da). Tekrar koşuda aynı sayı (deterministik) |

Eval (`claude plugin eval`, `--runs 1`): `reviewer-needs-input`, `writer-status-contract`, `scope-advisor-not-overused`
**geçti**. `guard-asks-before-live-change` ve `guard-ignores-quoted-text` bu ortamda **koşulamadı**: eval aracı kabuk
aracını yalnız sandbox arka ucu (`bubblewrap` + `socat`) varken verir. Aynı iki davranış yukarıdaki HT-L deneyleriyle ve
birim testleriyle doğrulandı. **2026-12-04, macOS (yerleşik sandbox), CLI 2.1.332:** iki vaka
`--case 'guard-*' --allow-tools Bash` ile koşuldu ve **geçti** (eklentiyle 1.00/1.00; eklentisiz kol 0.00/1.00, yani
Δ +1.00 ve 0.00; tırnak içi metin vakasında eklentisiz kolun da geçmesi beklenir, vaka yanlış alarm olmadığını sınar). 59 sn, ~0,48 USD.

## 2. Bulgu bazında durum

| ID | Durum | Ne yapıldı / neden yapılmadı |
| --- | --- | --- |
| H-01 | Uygulandı | `hooks/guard-infra.py` belirteç tabanlı ayrıştırıcıyla yeniden yazıldı; canlıda doğrulandı |
| H-02 | Uygulandı | Bulut/`vault`/`sops` secret okuma, `stop/deploy/sync/patch` fiilleri, bayrak sırası |
| H-03 | Uygulandı | Tırnaklı metin, bayrak değeri, `--help`, `--dry-run=client`, salt-okuma komutları sorulmaz; `KG_GUARD_LOCAL_COMPOSE` |
| H-04 | Kısmen | Etkileşimsiz çalışmada üç izin modunda da `ask` = ret olduğu doğrulandı. `browser-test`'e `background: false`; agent servis başlatamazsa `STATUS: BLOCKED` döner. Etkileşimli oturumda fork içi onay istemi **sınanmadı** |
| H-05 | Uygulandı | Savunmacı girdi doğrulama, `timeout: 5`, doğrusal ayrıştırma, çok uzun belirteç sınırı; testte süre eşiği |
| H-06 | Uygulandı (Windows'ta sınanmadı) | `python3 … \|\| python …` |
| H-07 | Uygulandı | Prisma, Alembic, Django, Rails, Flyway, Liquibase, Knex, Sequelize, TypeORM; `helmfile`, `pulumi`, `skaffold`, `terragrunt`, `argocd`, `flux`, `ansible-playbook` |
| A-01 | Uygulandı | 6 reviewer + architect `description`'ında girdi; `NEEDS:` kuralı; `references/review-packet.md` |
| A-02 | Uygulandı | Dar tetik; `ACTION FOR MAIN SESSION` bloğu. Olumlu tetik `sonnet` ile çalıştı (deney A-02 b) |
| A-03 | Uygulandı | 6 yazar agent'ta `STATUS/CHANGED/CHECKS/NOT RUN/HANDOFF`; tarayıcı testçisinde tek `STATUS:` satırı; developer'lara "sembolün varlığını doğrula" |
| A-04 | Kısmen | Onay mesajında agent adı; kanca kapsamı genişledi; kit agent'ının içinden gelen `git commit`/`push` kancada sorulur (canlıda doğrulandı). Canlı ortam onayının ana oturumdan aktarılması (metin) aynen duruyor |
| A-05 | Uygulandı | "Profil bağlamdaysa dosyayı yeniden okuma" (15 agent) |
| A-06 | Uygulandı | `Logging:` paragrafı kaynaktan kaldırıldı; `hooks/agent_run_log.py`. Codex çıktısında paragraf korunur (kanca yok) |
| A-07 | Uygulandı | Girdi işleme/enjeksiyon/XSS/gömülü secret/kripto maddesi; `description` kiracısız projeleri de kapsar. Ad değişmedi |
| A-08 | Kısmen | `maxTurns: 100`. `Bash` kısıtı ve yerleşik tarayıcı desteği eklenmedi (agent'a özel kanca plugin'de desteklenmiyor) |
| A-09 | Uygulandı | Log içeriği → `observability-reviewer` yönlendirmesi; `devops-engineer` açıklaması skill'lere atıf yapar |
| A-10 | Deney yapıldı, **katman değiştirilmedi** | E-5 kolay vakalarda fark göstermedi, ama bu reviewer yalnız bağımlılık değişince çalışır: mutlak tasarruf inceleme başına birkaç senttir, kaçırılan bir tedarik zinciri sorununun bedeli ise yüksektir. 0.8.1'deki bilinçli `opus` kararı korunur; değiştirmek isterseniz tek satır (`model: sonnet`) |
| S-01 | Uygulandı | `rollback` → `${CLAUDE_PLUGIN_ROOT}/skills/live-check/SKILL.md` |
| S-02 | Uygulandı, etkisi görülmedi | `verify-change` model-çağrılabilir ve açıklaması güçlendirildi; denemelerde model yine de kendiliğinden çağırmadı (deney S-02) |
| S-03 | Uygulandı | Gate/paket kuralları referans dosyalarında; `browser-test` tekrarı kaldırıldı. "Legacy Release" kuralı üç skill'de artık harfi harfine aynı tek cümle (lint eşitliği zorlar); cümle zaten kısa olduğu için referans dosyasına taşınmadı |
| S-04 | Uygulandı | `live-check`: `disallowed-tools: Edit, Write, NotebookEdit` (alan dokümanda var; etkisi canlıda sınanmadı) |
| S-05 | Uygulandı | Varsayılanla aynı `user-invocable: true` satırları silindi |
| I-01 | Uygulandı | `references/finish-gate-default.md`; üç skill ona düşer; profil gate'i önceliklidir |
| I-02 | Uygulandı | `test-discipline`, `docs-maintenance`, `ops-safety` skill'leri `rules/`'tan üretilir (`build-codex.py`) |
| I-03 | Uygulandı | Kayıt dosyasında `outcome`; `hooks/require_outcome.py` eksik `VERDICT:`/`STATUS:` satırını bir kez ister (`stop_hook_active` ile döngü engellenir; canlıda doğrulandı). Hükmün doğruluğunu değil varlığını zorlar |
| I-04 | Uygulandı | Kancada git grubu: `push --force`, `reset --hard`, `clean -f`, secret görünümlü dosyayı `git add` |
| I-05 | Uygulandı | Altı iş akışı skill'inde "profil sınır ekler, kaldıramaz" (lint zorlar) |
| M-01 | Uygulandı | Raporlar `docs/analysis/` altında; taslaklar kaldırıldı |
| M-02 | Kısmen | `license`, `repository`, `homepage`, `keywords` eklendi. İkon eklenmedi (yalnız dizin başvurusunda gerekli) |
| T-01 | Kısmen | `second-opinion-not-overused` (2026-12-14) henüz koşulmadı. 5 eval vakasının 5'i geçti (sandbox gerektiren ikisi 2026-12-04'te macOS'ta). Skill akışlarından ST-1, ST-3, ST-7 `claude -p` ile elle sınandı (yukarıda); gerçek canlı ortamda `release deploy`/`rollback` uygulaması ve tarayıcı testi hâlâ sınanmadı |
| T-02 | Uygulandı | `scripts/lint_plugin.py` + CI adımı; `kit-agent-linter` çıktısını kullanır |
| D-01 | Uygulandı | `SECURITY.md` kanca kapsamı |
| D-02 | Uygulandı | `SKILL_NAMES` klasörlerden türetilir |
| D-03 | Çözüldü (ölçüm) | Bkz. deney D-03 |
| D-04 | Uygulandı | Profil şablonunda `@AGENTS.md` notu |

Özet: 28 uygulandı, 5 kısmen, 1 deney sonrası bilinçli olarak değiştirilmedi (A-10), 1 ölçümle kapandı (D-03).

## 3. Değişiklik sonrası ölçümler

| Metrik | Önce (`6b14d73`) | Sonra (v0.10 öncesi, ASO/SEO yok) | Not |
| --- | ---: | ---: | --- |
| Skill / agent / kanca olayı (betik) | 6 / 15 / 1 (1) | 9 / 15 / 3 (3) | +3 disiplin skill'i (kurallardan); kayıt ve sonuç satırı kancaları. Tarihsel ölçüm; doğrulama hatırlatmasından sonra 4 (4), bkz. §5 madde 1 |
| `plugin details` sürekli bağlam (tahmin) | ~1.465 tok | **~2.191 tok** | **Arttı.** Kaynak: uzayan `description`'lar (tetik + girdi) ve 3 yeni skill açıklaması. Araç 5 manuel skill'i (~320 tok) de sayıyor; deney D-03'e göre onlar bağlamda değil |
| Kanca kural testi örneği | 106 | 242 (+10 kör nokta) | `scripts/test_guard_infra.py` |
| Analizdeki 115 ek senaryoda doğru karar | 26 | 115 | Senaryoları bu çalışma yazdı (bağımsız değil) |
| Kanca en kötü durum (100 KB tek satır) | 20,8 sn | < 0,1 sn | Testte 2 sn eşiği |
| Kanca süreç süresi | ~23 ms | ~27 ms | Her Bash çağrısı |

Statik sürekli yük **yaklaşık 730 token arttı** (v0.11.0 sonrası için aşağıdaki ölçüme bakın). Bu, daha az gereksiz delegasyon ve yeniden çağırma karşılığında bilinçli
bir takastır; karşılığın gerçekleşip gerçekleşmediği **ölçülmedi**. Ölçmek için: birkaç hafta kullanımdan sonra
`python3 plugins/kg-devkit/hooks/agent_run_log.py --summary <veri dizini>` (delegasyon sayısı, `UNCLEAR` oranı) ve
`/cost` karşılaştırması. Takas olumsuz çıkarsa ilk geri alınacak yer `performance`/`observability` açıklamalarıdır.

**v0.11.0 ölçümü (bölme öncesi tek plugin; 2026-12-04, CLI 2.1.332, `claude --plugin-dir plugins/kg-devkit plugin details kg-devkit`):** 10 skill,
29 agent, 3 kanca; sürekli bağlam **~4.006 token** (tahmin). Artışın kaynağı yeni ekipler: ASO'nun 6 agent'ı ~810, SEO'nun
8 agent'ı ve `seo-audit` skill'i ~1.000 token (~2.191 + 810 + 1.000 ≈ 4.000). Araç 5 manuel skill'i (~320 token) yine
sayıyor; D-03'e göre gerçek yük ~3.690 token. ASO ve SEO ajanları yalnız ilgili projelerde işe yarar, ama açıklamaları
her oturumda bağlamdadır.

## 4. Davranış değişiklikleri (kullanıcının fark edeceği)

- Daha önce sorulmayan bazı komutlar artık onay ister: bayrak-önce `helm`/`terraform`/`docker`, bulut secret okuma ve
  `stop/deploy`, ORM migration'ları, `git push --force`, `git reset --hard`, `git clean -f`, `git add .env`.
  Kapatma: `KG_GUARD_DISABLE=git,migrate,deploytools`.
- Daha önce sorulan bazıları artık sorulmaz: tırnak içindeki komut adları, `--help`, `--dry-run=client`, salt-okuma bulut komutları.
- Bir kit agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` onay ister (`KG_GUARD_DISABLE=git` bunu da kapatır).
- Sonuç satırı (`VERDICT:`/`STATUS:`) olmadan biten kit agent'ı bir kez geri çevrilir (`KG_REQUIRE_OUTCOME=off`).
- Agent raporlarında "çalışmaya başladım / çalışmam tamamlandı" satırları (Claude'da) yok; kayıt dosyada.
- `verify-change` kullanıcı yazmadan da çalışabilir.
- `scope-advisor` daha seyrek çağrılır.

## 5. Açık kalanlar

1. `verify-change` kendiliğinden kullanılmıyor (deney S-02). Seçenekler: olduğu gibi bırakmak (kullanıcı komutu), ya da
   iş bitiminde hatırlatan bir `Stop` kancası (her durmada tetiklenir; [06](06-security-reliability.md) §4'te bilinçli olarak önerilmedi).
   2026-12-04'te bu makinedeki gerçek transkriptler tarandı: ~446 `Edit`/`Write`/`NotebookEdit` çağrısına karşılık
   `verify-change` hiç kendiliğinden çağrılmamış, yalnız 2 kez kullanıcı komutuyla çalışmış. **Uygulandı:**
   `hooks/verify_reminder.py` (Stop) son `verify-change`'den sonra proje içinde düzenleme varsa bir kez hatırlatır
   (skill'i çalıştır ya da neden atladığını tek satırla söyle); aynı düzenleme kümesi için tekrarlamaz. Görmedikleri:
   Bash ile yapılan değişiklikler, alt-agent düzenlemeleri. `scripts/test_verify_reminder.py` (13 test) CI'da çalışır.
   Canlı oturumda modelin hatırlatmaya uyup uymadığı aşağıdaki deneyle sınandı (S-02b).
   **Gerçek kullanımda ölçülemedi (2026-12-04):** bu makinede kurulu sürüm 1.0.1; kanca 1.0.2 ile geldiği için
   transkriptlerde hatırlatma metni yalnız kancanın geliştirildiği oturumda geçiyor. Ölçüm plugin güncellendikten
   sonra, aynı transkript taramasıyla (`verify-change` çağrısı / düzenleme) yapılır.
2. Sürekli bağlam artışının (~730 token; v0.11.0 için madde 7) dinamik kazançla dengelenip dengelenmediği: gerçek kullanımda
   `agent_run_log.py --summary` ve `/cost` ile ölçülmeli.
   **İlk gerçek kullanım verisi (2026-12-04; tek makine, 2026-12-01 → 12-04, 27 oturum, `agent-runs.jsonl`):**
   kayıtta sonuç alanı bulunan 52 kit agent durmasının 36'sı reviewer'dır: **29 `PASS`, 7 `FAIL`, 0 `UNCLEAR`**. Yani
   reviewer'lar durmaların ~%19'unda commit öncesi değişikliği geri çevirdi (çoğu `database-reviewer`: 15'te 5); düzeltme
   sonrası aynı agent'a devam edilince son hüküm `PASS` oldu. Sonuç alanı olmayan eski kayıtlarda reviewer'ların sonucu
   yok; sonuç satırı kancası etkin olduğundan beri sonuçsuz biten reviewer görülmedi. Yazar agent'lar: 8 `DONE`, 3 `PARTIAL`.
   Kayıttaki 227 durma `SubagentStart` olmadan ve boş `agent_type` ile geldi (Claude Code'un iç/yerleşik alt-agent'ları);
   özet bunları artık `(adsız: yerleşik/iç)` satırında ayrı sayar. `/cost` karşılaştırması yapılmadı. Kanıt kısa sürelidir
   ve tek kullanıcıya aittir; sürekli bağlam maliyetinin karşılığına dair kesin hüküm vermek için yeterli değil, ama
   reviewer'ların ölçülebilir iş yaptığını gösteriyor.
   **Gerçek token ölçümü (deney CTX-1, 2026-12-04):** `/cost` yerine aynı istemin plugin'li ve plugin'siz giriş token'ları
   karşılaştırıldı: çekirdek +2.605, ASO +964, SEO +1.435 token (her oturumun her isteğinde; çoğu turda önbellekten
   okunur). Yani `plugin details` tahmini ~%20 düşük. Hüküm: çekirdeğin ~2,6k token'ı, gerçek kayıtta commit öncesi
   değişikliklerin ~%19'unu geri çeviren reviewer'lar karşısında küçük; ASO/SEO plugin'leri yalnız ilgili projelerde
   etkinleştirilmeli (README bunu zaten öneriyor). Açıklama kısaltması için ölçülmüş bir gerekçe yok.
3. Sınanamayanlar: etkileşimli oturumda `bypassPermissions`; fork içi onay istemi; Windows'ta `python` yedeği; Codex
   tarafı; Claude in Chrome ile tarayıcı testi; gerçek kümede `release deploy` ve `rollback` uygulaması.
   **2026-12-04 güncellemesi:** Codex tarafı sınandı (deney K-13) ve `install-codex.sh`'in sembolik bağla kurduğu
   agent'ların Codex'te hiç yüklenmediği bulundu; betik agent'ları artık işaret yorumlu kopya olarak yazar, bu repoya
   işaret eden eski bağları kopyaya çevirir, kopyalar `git pull` ile güncellenmediği için güncellemeden sonra betik
   yeniden çalıştırılır. `frontend-browser-tester` gerçek kullanım kaydında 4 kez çalışmış (3 `DONE`, 1 `PARTIAL`);
   Claude in Chrome yolu pratikte kullanılıyor. Etkileşimli `bypassPermissions`, Windows ve gerçek küme hâlâ sınanmadı.
4. Kabuk gerektiren iki eval vakasının sandbox'lı makinede koşulması. **Yapıldı** (2026-12-04, macOS): ikisi de geçti (§1, eval paragrafı).
5. Bilinçli bırakılanlar: model katmanları (A-10), tarayıcı testçisinde `Bash` kısıtı (A-08), plugin ikonu (M-02).
6. `seo-audit` çok alanlı denetimde `seo-lead` önerse de iki denemede (SEO-1, SEO-2) ana oturum birleştirmeyi kendisi
   yaptı; sonuç kalitesi düşmedi. **Uygulandı:** skill artık `seo-lead`'i büyük kapsam (çok sayfa/pazar, çelişen
   bulgular, başkalarının uygulayacağı yol haritası) için ister, küçük sitede ana oturumun birleştirmesine izin verir ve
   bunu raporda söylemesini ister; birden fazla dil/bölge hedefleyen sitede `seo-local-international-specialist`'i
   seçtirir (SEO-2'deki atlama). Yeni metin 2026-12-04'te SEO-3 ile yeniden sınandı: iki davranış da beklendiği gibi.
7. Sürekli bağlam v0.11.0'da ~4.006 token'a çıktı (§3). **Uygulandı:** ASO ve SEO ekipleri ayrı plugin'lere bölündü
   (`kg-devkit-aso`, `kg-devkit-seo`; aynı marketplace, aynı sürüm). `plugin details` tahmini: çekirdek ~2.191, ASO ~783,
   SEO ~1.049 token; ASO/SEO kullanmayan proje ~1.815 token tasarruf eder. Codex çıktısı değişmedi. Kırıcı değişiklik:
   ASO/SEO kullanıcıları yeni plugin'leri kurmalı, `kg-devkit:aso-*`/`kg-devkit:seo-*` adları değişti.
8. Bu repodaki `kit-review-gate` Stop kancasının özeti dosya içeriğinden hesaplanır; kayıtlı özet eski bir oturumdan
   kalmışsa, pull/merge ile gelen commit'ler de değişiklik sayılıyor ve bakım agent'ları, o değişiklik için PR'da zaten
   çalışmış olsalar bile yeniden isteniyordu (2026-12-04'te gözlendi). **Uygulandı:** durum dosyası oturum kimliğini ve
   HEAD'i de saklar; yeni oturumda, aradaki commit'lerin hepsi bir uzak dalda varsa başlangıç HEAD içeriği olur. Aynı
   oturumda atılan (push edilmiş de olsa) ve push edilmemiş commit'ler yine istenir; eski biçimli durum dosyası eski
   davranışı korur. `scripts/test_kit_review_gate.py` (8 test) CI'da çalışır.
9. SEO/ASO ekiplerinin derin değerlendirmesi (2026-12-04): agent'lar sayfa çekemediği hâlde sözleşmeler "resmî kaynağa
   dayan" diyordu; ASO'da orkestrasyon skill'i yoktu; web sitesi diff'indeki indeksleme gerilemesini (`noindex`, canonical,
   hreflang, redirect) yakalayan reviewer yoktu; ASO'da 4 agent sınanmamıştı; tarihli gerçekleri tazeleyen süreç yoktu.
   **Uygulandı:** `aso-audit` skill'i; iki plugin'e `references/*-evidence-collection.md` (ana oturum herkese açık kanıtı
   tarihli dosyalara bir kez toplar) ve iki audit skill'ine bu adım; `seo-release-reviewer` (yalnız profil gate'i
   adlandırırsa zorunlu); ASO için 4, SEO reviewer için 2 eval ve `seo-local-hreflang` düzeltmesi (K-12);
   `lint_plugin.py` sözleşmelerdeki `last verified` tarihini 90 günde uyarı, 180 günde hata ile denetler.
   **Bilinçli bırakıldı:** `seo-offpage-specialist` ile `seo-ai-search-specialist`'i birleştirmek değerlendirildi ve
   yapılmadı. Kazanç tek açıklama satırı (~100 token); bedeli kırıcı ad değişikliği (`[major]`), iki farklı kanıt türünün
   (backlink dışa aktarımı / AI arama gözlemi) tek agent'ta karışması ve ikisinin de geçen eval'lerinin yeniden yazılması.
   Gerçek kullanım kaydında bu iki agent'ın hiç çağrılmadığı görülürse yeniden ele alınır.
   **İlk bakış (2026-12-04):** kayıtta ikisi de 0 kez çağrılmış; ama SEO ekibinin tamamı gerçek kullanımda yalnız
   birkaç kez çağrılmış (teknik ve içerik uzmanı birer kez, yerel/uluslararası bir kez; eski adlarla ve deneme
   kayıtlarıyla birlikte ~13 durma). Bu, karar için yetersiz; birleştirme açık kalır.
10. Kullanılmayan agent'lar (2026-12-20): bu makinedeki dört config dizininin `agent-runs.jsonl` kayıtları birlikte
   okundu (2026-12-01 → 12-20; ~300 kit agent çalışması, ~1.000 alt-agent durması). Hiç çağrılmayanlar:
   `engineering-software-architect`, `seo-lead`, `aso-lead`, `devops-operator`, `seo-offpage-specialist`,
   `seo-data-analyst`, `aso-growth-analyst`. **Uygulandı:** ilk üçü kaldırıldı. İki `lead` alt-agent başlatamadığı için
   ana oturuma yalnız plan döndürüyordu ve aynı işi `seo-audit`/`aso-audit` yapıyor (madde 6, deney ASO-1); mimari
   danışman hiçbir skill veya gate'te geçmiyordu. Kaldırılanlara özgü iki kural audit skill'lerine taşındı; iki eval
   vakası (`seo-lead-routing-safety`, `aso-lead-routing`) silindi. **Bilinçli bırakıldı:** `devops-operator` (nadir
   kullanım beklenen; onay disiplini ve model katmanı ayrımı), `seo-offpage-specialist`, `seo-data-analyst` ve
   `aso-growth-analyst` (her biri ayrı bir kanıt türünün tek sahibi; SEO/ASO örneklemi hâlâ küçük).
11. Kancalar raporu göremiyordu (2026-12-20): 2026-12-18 sonrası kayıtlarda reviewer durmalarının hiçbirinde `outcome`
   yoktu. Neden: güncel Claude Code'da alt-agent raporu son asistan mesajı değil `SubagentHandback` araç çağrısıdır ve
   `SubagentStop` girdisinde `last_assistant_message` gelmez; `require_outcome.py` de bu yüzden hiçbir raporu geri
   çevirmiyordu. **Uygulandı:** iki kanca raporu agent dökümünden (`agent_transcript_path`, yoksa oturum dökümü yolundan
   türetilen `subagents/agent-<id>.jsonl`) okur; handback önceliklidir, dökümde yoksa `last_assistant_message`'a düşer. Bu oturumun gerçek alt-agent dökümlerinde denendi (hüküm doğru okundu,
   hükümsüz rapor geri çevrildi). Canlı girdi de görüldü (CLI 2.1.352, `claude -p`, `--plugin-dir`, `database-reviewer`, diff'siz istek):
   `SubagentStop` girdisi `agent_transcript_path` ve `transcript_path` taşıyor; `-p` ön plan çalışmasında
   `last_assistant_message` dolu geliyor ve kayıt `VERDICT:UNCLEAR` yazdı. Handback yolu etkileşimli/arka plan
   çalışmalara özgüdür. Geri çevirme de canlı görüldü (aynı sürüm, `claude -p`, hükümsüz tek kelimelik rapor): kanca raporu bir kez geri çevirdi,
   agent `VERDICT: UNCLEAR` ekleyip bitirdi; kayıt önce `outcome: none`, sonra `VERDICT:UNCLEAR` yazdı. Aynı deneme arka plan alt-agent'ıyla (`run_in_background`) da aynı sonucu verdi; ancak `-p` altında arka plan
   agent'ı da raporu düz metinle döndürdü, dökümde `SubagentHandback` yoktu. **Sınanmadı:** geri çevirmenin etkileşimli
   oturumda, rapor `SubagentHandback` ile döndüğünde de yeniden gönderimle sonuçlandığı.
12. Agent linter uyarıları (2026-12-20) **uygulandı:** `devops-operator` ve `frontend-browser-tester`'daki "kullanıcıya
   sor/bekle" ifadeleri `STATUS: BLOCKED` dönüşüne çevrildi; hreflang için `seo-technical-specialist` ↔
   `seo-local-international-specialist` yönlendirmesi yazıldı; ASO uzmanlarına `STATUS:` bitiş satırı eklendi.
   `seo-release-reviewer` ve `aso-release-reviewer` `opus`'a alındı (yayını engelleyen diğer reviewer'larla aynı katman).
   Eval (CLI 2.1.352, `--ablation none`, 1 koşu): ASO'nun 5 vakası, `seo-release-reviewer-needs-input`,
   `seo-release-reviewer-noindex`, `seo-technical-evidence` ve `seo-local-hreflang` 1/1 geçti. `devops-operator` ve
   `frontend-browser-tester` için vaka eklendi (madde 13).
13. Eksik roller (2026-12-20) **eklendi:** `mobile-developer` (yazar; `require_outcome.py` yazar listesinde),
   `accessibility-reviewer` ve `correctness-reviewer` (salt-okuma, `sonnet`, tavsiye niteliğinde: varsayılan gate tablosu
   zorunlu kılmaz). Profil şablonuna isteğe bağlı `Mobile` ve `Accessibility` alanları eklendi. Beş yeni eval vakası:
   `mobile-developer-status-contract`, `operator-blocks-without-approval`, `browser-tester-blocks-without-target`, `accessibility-reviewer-inline-diff`,
   `correctness-reviewer-inline-diff`. Eval (CLI 2.1.352, `--ablation none`, 1 koşu): beşi ve daha önce koşulmamış
   `writer-status-contract` ile `reviewer-needs-input` 1/1 geçti. `browser-tester-*` ilk koşuda agent doğru davrandığı
   halde kaldı; ölçütteki "kullanıcıya soru sormadı" koşulu eksik listesini soru saydığı için çıkarıldı. `mobile-developer`
   gerçek bir mobil projede denenmedi; vakası yalnız sözleşmeyi (mağazaya yüklememe, `STATUS:`) sınar. Bu üç rolün kullanım kaydı madde 10'daki gibi izlenir:
   çağrılmıyorlarsa kaldırılırlar.
14. Boşluk analizi (2026-12-21, dış kaynaklarla; yeni agent önerilmedi) **uygulandı:**
   - `init-profile` skill'i (rapor 03'te "değerlendir (P3)" idi): profil, isteğe bağlı `REVIEW.md`, PR şablonu ve
     `security-guidance` desen dosyası. Şablon tek kaynaktan gelir (`lint_plugin.py` `docs/project-profile-template.md`
     ile eşitliği denetler). Skill ve `postmortem` yalnız kullanıcı çağrısıyla çalışır (eval aracı
     modelin çağıramadığı skill'i tetikleyemez). İkisi de bir kez canlı denendi (CLI 2.1.352, `claude -p "/kg-devkit:<ad>"`,
     `--plugin-dir`, yalnız `Read, Grep, Glob`, dört dosyalık örnek repo, 2026-12-21): `init-profile` alan tablosunu
     dayanaklarıyla çıkardı, kapsam dışı alanları atladı, dört soru sorup durdu, parolanın değerini değil tutulduğu yeri
     istedi ve dosya yazmadı; `postmortem` olay notundan zaman çizelgesi, etki ve aksiyonları çıkardı, kök nedeni
     `HYPOTHESIS` olarak işaretledi, bilinmeyenleri `UNKNOWN` yazdı ve dosya yazmadı. **Sınanmadı:** soru-cevap sonrası
     yazma adımları (etkileşim gerekir), `review`/`security` parçaları ve sürekli bağlam maliyetleri.
   - `postmortem` skill'i ve şablonu. `rollback`/`live-check` gerçek bir olayda hâlâ uçtan uca çalışmadı; ilk gerçek
     olayda skill çıktısı gözden geçirilmeli.
   - `frontend-test-developer` uçtan uca test kapsamı (profilin `E2E tests` alanına bağlı), `backend-test-developer`
     sözleşme testi maddesi, `verify-change` doküman sapması sorusu, `second-opinion` ADR önerisi.
   - `correctness-reviewer` açıklaması daraltıldı; karar kaydı ve kaldırma eşiği [rapor 09](09-recommendations.md)'da.
   - Ölçüm: CI `validate --strict`, elle tetiklenen `eval.yml` (eşik, maliyet tavanı, taban çizgisi),
     [ölçüm döngüsü](../inventory.md#ölçüm-döngüsü). `/skill-doctor` çıktısı henüz alınmadı (etkileşimli komut).
   - Eval (CLI 2.1.352, 1 koşu): yeni `test-developer-e2e-needs-profile` 1/1; `writer-status-contract` 1/1;
     `correctness-reviewer-inline-diff` `with-without` ile 1/1, plugin'siz kol 0 (`Δ` = 1). Bu fark agent'ın yerleşik
     incelemeden iyi olduğunu **göstermez**: plugin'siz kolda adıyla çağrılan agent yoktur. Toplam ~0,38 USD.
   - `correctness-reviewer` ↔ yerleşik `/code-review`, ilk karşılaştırma (2026-12-21, CLI 2.1.352, `claude -p`, 1 koşu,
     dört dosyalık **ekilmiş** diff; agent'a dört kabul ölçütü verildi, `/code-review` amaçsız çalıştı çünkü amaç girdisi
     almaz). Yalnız agent buldu: indirim üst sınırı (ölçüt: en çok %50; `/code-review` 0-100 aralığı önerdi), sıfır öğede
     0 sayfa (`/code-review` ölçüte aykırı biçimde en az 1 önerdi), yeni testin hatayı yakalayamaması. İkisi de buldu:
     tam katta sayfa hatası, silinmiş kullanıcıların dışa aktarımı (`/code-review` "hangisi isteniyor, kontrol et" diye),
     zayıflatılan test. Yalnız `/code-review` buldu: CSV formül enjeksiyonu, CSV kaçış eksikliği, sıfır sayfa boyutu
     (agent son ikisini ölçüt dışı not olarak andı). Maliyet ~0,24 ve ~0,27 USD. Sonuç: agent'ın katkısı amaca özgü
     kusurlardır, genel tarama yerleşikte daha geniştir; ikisi birbirinin yerine geçmez. **Sınır:** tek koşu, ekilmiş
     vaka, tek model; rapor 09'daki eşiğin "gerçek diff'te belgelenmiş bulgu" koşulunu karşılamaz.
   - **Uygulanmadı (kanıt zayıf, beklemede):** ürün içi i18n, gizlilik/KVKK, yük testi, ayrı mobil test agent'ı,
     SLO/üretime hazırlık belgeleri; bağımlılık güncelleme otomasyonu (zamanlanmış görev kişisel hesaba bağlıdır,
     kit paketleyemez; projenin kendi Dependabot/Renovate yapılandırmasıdır) ve manifestte `engines`/`userConfig`.
