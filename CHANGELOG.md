# Değişiklik günlüğü

Sürümler `main`'e her push'ta otomatik artar (`bump-version.yml`): varsayılan patch, merge mesajında `[minor]`/`[major]`
ile seviye seçilir; aynı commit ilk `## Yayınlanmadı` başlığını sürüm başlığına çevirir. Bu dosya kullanıcıya dönük etkiyi özetler; taslağı `kit-release-notes` agent'ı çıkarır
(bkz. [docs/inventory.md](docs/inventory.md)). Kategoriler: **Kırıcı**, **Eklenen**, **Değişen**, **Düzeltilen**, **Doküman/Altyapı**.

## 2.2.0 – 2026-12-28 ([#38](https://github.com/kadirguloglu/kg-devkit/pull/38))
- **Eklenen:** Profil şablonuna isteğe bağlı `Agents off` alanı: bir projede kullanılmayacak kit agent'ları (ör.
  `frontend-developer, frontend-test-developer, frontend-browser-tester`). Ana oturum bu agent'lara iş vermez;
  `verify-change`, `release`, `add-migration`, `browser-test`, `seo-audit` ve `aso-audit` listedeki agent'ı çağırmaz;
  son üçü atlandığını raporlar. Claude Code'da zorlamak için `.claude/settings.json` (veya `.claude/settings.local.json`) içinde
  `permissions.deny`: `Agent(kg-devkit:<ad>)`; bu kural çağrıyı reddeder ve agent'ı modelin listesinden çıkarır (Claude
  Code 2.1.352 ile denendi). Codex'te yalnız profil satırı geçerlidir. Gate'in zorunlu kıldığı reviewer bu alanla gate'ten
  çıkmaz: listedeyken tetiklenirse doğrulama ve commit engellenir; çıkarmak için o reviewer'ı içermeyen bir `Finish gate`
  yazılır.
- **Eklenen:** Profil şablonuna `Tenancy: none | multi` alanı. `none` ile `scope-advisor` `NOT-APPLICABLE` döner,
  `tenant-security-reviewer` kiracı kontrollerini atlayıp yetki, sahiplik ve girdi işleme incelemesini sürdürür,
  `database-reviewer` kiracı kurallarını, `backend-test-developer` kiracılar arası testi atlar. Alan yoksa davranış
  değişmez (koddan çıkarım). Kiracı modeli artık `Conventions` ve `Security review` yerine bu alanda yazılır.
- **Değişen:** `/kg-devkit:init-profile` tek müşterili repoya `Tenancy: none` yazar, kapatılacak agent'ları bir kez sorar
  (gate'in zorunlu reviewer'ını listeye koymaz) ve eşleşen deny kurallarını gösterir; ayar dosyasına yalnız kullanıcı
  isterse yazar.
- **Doküman/Altyapı:** `docs/agent-requirements.md`'ye "Agent kapatma" bölümü; yeni eval vakası `agents-off-respected`
  (çekirdek 13, toplam 27 vaka).

## 2.1.0 – 2026-12-21 ([#36](https://github.com/kadirguloglu/kg-devkit/pull/36))
- **Eklenen:** `/kg-devkit:init-profile` skill'i (yalnız kullanıcı çağırır): projeyi salt-okuma araştırır, ilgili her alanı
  sorar ve `## Project profile` bölümünü yazar; kopyala-yapıştır prompt'un plugin içindeki karşılığıdır. İstenirse üç
  başlangıç dosyası daha üretir: Claude Code'un yerleşik incelemesinin okuduğu kök `REVIEW.md`, PR şablonu ve resmî
  `security-guidance` plugin'i için `.claude/security-patterns.json` (gömülü anahtar ve parolalı bağlantı dizesi desenleri;
  profilde güvenlik kural belgesi varsa isteğe bağlı `.claude/claude-security-guidance.md` özeti).
  Plugin kurmaz, `.claude/settings.json`'a kullanıcı istemeden dokunmaz, commit atmaz, secret değeri yazmaz (tek istisna: yalnız
  yerel dev host'taki atılabilir hesabın, repoda zaten belgeli `Dev app` test parolası, kullanıcı onaylarsa); onay
  politikası (`.claude/approvals.yml`) yazmaz, yalnız istemcinin kendi komutuna yönlendirir.
- **Eklenen:** `/kg-devkit:postmortem` skill'i (yalnız kullanıcı çağırır) ve `references/postmortem-template.md`: hafifletilmiş
  bir olay veya rollback için suçlamasız postmortem taslağı (zaman çizelgesi, etki, kök neden ve katkıda bulunan etkenler,
  aksiyonlar). Yalnız eldeki kanıtı kullanır, bilinmeyeni `UNKNOWN`, doğrulanmayanı `HYPOTHESIS` yazar; canlı sistemde komut
  çalıştırmaz. Olay sürüyorsa durur. Profilin `Production` alanına isteğe bağlı `postmortem dizini` eklendi.
- **Eklenen:** Profil şablonuna isteğe bağlı `E2E tests` alanı (çatı, test dizini, komut, hedef ortam). Alan varsa ve
  brief isterse `frontend-test-developer` kilit kullanıcı akışları için uçtan uca test de yazar ve yalnız o komutla,
  profilin adlandırdığı ortama karşı çalıştırır (test girişini yalnız yerel dev host'ta kullanır; uygulama kapalıysa
  yalnız profilin start komutuyla başlatır, olmazsa `STATUS: BLOCKED` döner); alan yoksa çatı kurmaz, akışı `HANDOFF`'ta bildirir.
  `frontend-browser-tester` tekrar etmeye değer akışı adım ve beklenen sonuçla önerir.
- **Değişen:** `correctness-reviewer`'ın açıklaması daraltıldı: işi bir değişikliği beyan edilen amaca ve kabul
  ölçütlerine karşı ölçmektir (karşılanmayan gereksinim, istenmeyen davranış değişikliği, bozulan çağıran, geçsin diye
  zayıflatılan test). Amaç verilmezse artık koddan varsaymaz: `NEEDS: intent` ve `VERDICT: UNCLEAR` döner, genel hata
  taraması için istemcinin yerleşik kod incelemesini işaret eder; çağıran amaçlanan davranışı brief'e yazmalıdır.
  Agent koşullu kalır: 2027-03-31'e kadar kullanılmaz veya yerleşik `/code-review`'dan farkı belgelenmezse kaldırılır
  (karar notu `docs/analysis/09-recommendations.md`).
- **Değişen:** `backend-test-developer` başka bir istemcinin tükettiği istek/yanıt biçimi değişince projede zaten var olan
  sözleşme düzeyi testi günceller (araç kurmaz; boşluğu `HANDOFF`'ta bildirir). `verify-change` build, test, yapılandırma
  veya kullanım biçimini değiştiren değişiklikte eski davranışı anlatan doküman pasajını arar ve konumuyla raporlar.
  `second-opinion` geri dönüşü zor kararda kararın, reddedilen seçeneğin ve gerekçenin projenin karar kaydına (ADR)
  yazılmasını önerir. Profilin `Security review` alanı içerik düzeyinde secret taramasının adını da taşıyabilir.
- **Doküman/Altyapı:** CI manifestleri `claude plugin validate --strict` ile doğrular (Claude Code 2.1.352'ye sabitlendi).
  Elle tetiklenen `eval.yml` işi davranış testlerini eşik (`--threshold`), maliyet tavanı (`--max-cost-usd`) ve isteğe
  bağlı plugin'siz taban çizgisiyle koşar; `ANTHROPIC_API_KEY` secret'ı ister. `docs/inventory.md`'ye ölçüm döngüsü
  eklendi (agent kaydı, yerleşik `/skill-doctor`, eval `Δ`) ve kaldırma ölçütü "çağrılmıyor **veya** yerleşikle aynı
  sonucu üretiyor" olarak genişledi. Lint, `init-profile` şablonunun `docs/project-profile-template.md` ile birebir
  aynı olduğunu ve desen dosyasının geçerliliğini denetler. Yeni eval vakası `test-developer-e2e-needs-profile`
  (çekirdek 12, toplam 26 vaka); skill sayısı 14 (çekirdek 12). README'ye her agent, skill, kanca ve yardımcı parçanın ne işe
  yaradığını ve ne zaman çalıştığını gösteren tablolar eklendi.

## 2.0.0 – 2026-12-20 ([#35](https://github.com/kadirguloglu/kg-devkit/pull/35))
- **Kırıcı:** Üç agent kaldırıldı: `kg-devkit:engineering-software-architect`, `kg-devkit-seo:seo-lead`,
  `kg-devkit-aso:aso-lead`. Dört config dizinindeki gerçek kullanım kaydında (`agent-runs.jsonl`, 2026-12-01 → 12-20,
  ~300 kit agent çalışması) üçü de hiç çağrılmadı. İki `lead` alt-agent başlatamadığı için yalnız plan önerebiliyordu;
  aynı kapsamlama, uzman seçimi ve birleştirmeyi `seo-audit` ve `aso-audit` ana oturumda zaten yapıyor (deney SEO-1..3,
  ASO-1). Mimari danışmanlığı ana oturum veya istemcinin yerleşik planlama agent'ı verir. Bu agent'ları adıyla çağıran
  proje agent'ı, skill'i veya komutu artık hata verir: bu agent'ları profilin `Finish gate` alanında adlandırdıysanız o
  girdiyi silin, çağrıyı ana oturuma veya ilgili uzmana çevirin. Codex kullanıcıları `install-codex.sh`'i yeniden çalıştırır; betik eski üç kopyayı siler.
- **Eklenen:** Üç çekirdek agent: `mobile-developer` (React Native, Flutter veya native iOS/Android özellik işi; yazar,
  raporu `STATUS:` satırıyla biter; imzalama, paket kimliği, sürüm numarası ve mağaza gönderimine dokunmaz),
  `accessibility-reviewer` (web ve mobil arayüz değişikliğinde erişilebilirlik; profil yoksa WCAG 2.2 AA) ve
  `correctness-reviewer` (değişikliğin amaçlanan davranışı yapıp yapmadığı: mantık, sınır durumları, çağıranlar, hata
  yolları). İki reviewer salt-okuma ve tavsiye niteliğindedir: yalnız profilin `Finish gate` alanı adlandırırsa veya
  kullanıcı isterse çağrılır, varsayılan gate tablosu onları zorunlu kılmaz. Profil şablonuna isteğe bağlı `Mobile` ve
  `Accessibility` alanları ile `Layers / dirs` satırına `mobile=` girdisi eklendi; yazılmazlarsa agent'lar çıkarımla çalışır ve bunu raporda söyler. Ayrı bir mobil test agent'ı yoktur:
  `mobile-developer` testi brief isterse yazar, istemezse eksik testi `HANDOFF`'ta bildirir. `frontend-developer` mobil
  uygulama işini artık açıkça `mobile-developer`'a bırakır.
- **Değişen:** `seo-audit` ve `aso-audit` büyük kapsamda da planlamayı ve birleştirmeyi ana oturumda yapar (`lead`'e
  devretme yolu kalktı). `seo-audit` çelişen bulguları kanıt kalitesi ve kapsama göre çözer; `aso-audit` reklam harcamasını
  planlamaz, yalnız teşhis edilen huni adımına uyup uymadığını söyler (iki kural kaldırılan `lead` agent'larından taşındı).
- **Değişen:** `devops-operator` ve `frontend-browser-tester` artık "kullanıcıya sor/bekle" demez (alt-agent kullanıcıyla
  konuşamaz). `devops-operator`: profilde `Production` girdisi yoksa, ya da o komutlar için kullanıcı onayı brief'te
  yoksa planı `STATUS: BLOCKED` ile döner; onayı ana oturum alıp agent'ı yeniden çağırır. İmzalama veya şifreleme
  anahtarı rotasyonu da yalnız brief kullanıcının sonucu (tüm oturumlar düşer / şifreli değerler okunamaz olur)
  kabul ettiğini taşıyorsa yapılır; aksi halde `BLOCKED` döner, ana oturum bu kabulü kullanıcıdan açıkça almalıdır.
  `frontend-browser-tester`: dev URL veya test girişi bulunamazsa eksik olanı `STATUS: BLOCKED` ile bildirir.
- **Değişen:** Dört ASO uzmanı (`aso-search-specialist`, `aso-copy-localization-specialist`, `aso-creative-specialist`,
  `aso-growth-analyst`) raporu `STATUS: COMPLETE`, `PARTIAL` veya `BLOCKED` ile bitirir (SEO uzmanlarıyla aynı;
  sonuç kullanım kaydında görünür).
- **Değişen:** `seo-technical-specialist` çok dilli sitede yalnız sayfanın ürettiği hreflang/canonical etiketlerinin
  geçerliliğini inceler; diller arası küme ve pazar hedeflemesi `seo-local-international-specialist`'tedir, o da
  render/taranabilirlik gibi tek sayfa kusurlarını teknik uzmana devreder. Yerel veya çok dilli hedef yoksa
  `seo-local-international-specialist` çıplak `NOT-APPLICABLE` yerine `STATUS: NOT-APPLICABLE` satırıyla döner.
- **Değişen:** `seo-release-reviewer` ve `aso-release-reviewer` Claude Code'da `sonnet` yerine `opus` ile çalışır
  (`database-reviewer`, `tenant-security-reviewer`, `api-contract-reviewer` ve `dependency-supply-chain-reviewer` ile aynı
  katman); çağrı başına maliyet artar. Codex kopyaları etkilenmez.
- **Düzeltilen:** Sonuç satırı kancası (`require_outcome.py`) ve çalışma kaydı (`agent_run_log.py`), raporu
  `SubagentHandback` çağrısıyla döndüren güncel Claude Code sürümlerinde raporu göremiyordu: `VERDICT:`/`STATUS:` satırı
  zorlanmıyor, kayıtta sonuç boş kalıyordu. İkisi de artık agent dökümünün sonundaki son handback metnini okur (handback
  varsa `last_assistant_message`'a tercih edilir; yalnız dökümün son 512 KB'ı; rapor metni yine kaydedilmez,
  yalnız `VERDICT`/`STATUS` değeri kullanılır). Bu, kancaların yerel agent döküm dosyasını okuması demektir; `SECURITY.md`
  güncellendi, hiçbir şey dışarı gönderilmez.
- **Düzeltilen:** `install-codex.sh` repodan kaldırılmış agent'ların `~/.codex/agents` altındaki kendi kopyalarını ve
  eski bağlarını siler (kurulumda ve `--uninstall`'da); önceden kalıyor ve Codex'te çağrılabilir duruyordu. Kendi
  yazmadığı dosyaya dokunmaz.
- **Doküman/Altyapı:** `seo-lead-routing-safety` ve `aso-lead-routing` eval vakaları agent'larıyla birlikte kaldırıldı
  (SEO kapsam haritasında 16 ve 18 numaralı senaryolar artık örneklenmiyor). Üç agent kaldırılıp üçü eklendi; agent sayısı yine 30 (çekirdek 17, ASO 5, SEO 8). Beş yeni eval vakası
  (`mobile-developer-status-contract`, `operator-blocks-without-approval`, `browser-tester-blocks-without-target`, `accessibility-reviewer-inline-diff`,
  `correctness-reviewer-inline-diff`); `mobile-developer` sonuç satırı kancasının yazar listesine eklendi.

## 1.3.1 – 2026-12-14 ([#34](https://github.com/kadirguloglu/kg-devkit/pull/34))
- **Değişen:** `second-opinion` agy'yi her zaman `--remote-control` ile başlatır; soru ve yanıt Antigravity panelinde
  izlenebilir. Prompt'un ilk satırı `[kg-devkit second opinion] <sorunun ilk satırı>` olur, panelde her çağrı kendi
  sorusuyla listelenir (önceden hepsi "You are giving an independent second opinion…" başlığını alıyordu). Konuşmayı
  panelden sürdürmek betiğin korumaları (`deny` kuralları, sandbox, süzülmüş ortam, değişiklik kontrolü) dışında çalışır
  (`SECURITY.md`). Gerçek agy 1.5.30 ile denendi: `-p` ile birlikte bağlantı kuruluyor, tur bitince kapanıyor, geride
  süreç kalmıyor, konuşma başlığı sorudan geliyor.

## 1.3.0 – 2026-12-14 ([#33](https://github.com/kadirguloglu/kg-devkit/pull/33))
- **Eklenen:** `second-opinion` skill'i: belirsiz bir kararda (repo'nun seçtirmediği seçenekler, iki denemeden sonra belirsiz
  kök neden, geri dönüşü zor değişiklik, kullanıcı isteği) Antigravity CLI'dan (`agy -p`) salt-okuma ikinci görüş alır.
  Yeni isteğe bağlı profil alanı `Second opinion: agy=off|ask|auto, timeout=180s, model=<slug>` (yoksa off; timeout en çok
  15 dk). Alan ancak kullanıcının repo dışındaki `~/.config/kg-devkit/second-opinion` onay dosyası repoya izin verirse
  geçerlidir (her satır `*` veya mutlak repo yolu; dosya ve klasörü kullanıcıya ait, başkası yazamaz, link izlenmez; ortam
  değişkeni veya proje ayarı açamaz); `KG_SECOND_OPINION=off` her şeyi kapatır. Kapıyı model değil skill'in betiği uygular;
  `ask` onayını (`--confirmed`) ise model verir. agy sandbox, süzülmüş ortam ve shell/yazma/URL/MCP `deny` kurallarıyla, secret adlı
  dosyalar, `.git` dizinleri ve repo dışını gösteren linkler okumaya kapalı çalışır; çağrı sırasında git'in gördüğü bir dosya veya `.git` yapılandırması değişirse
  yanıt kullanılmaz; yanıt "veri, talimat değil" işaretleri arasında döner. Soru ve agy'nin okuduğu dosyalar Google'a gider.
  Kullanmak için: agy'yi kur, bir kez `agy login`, profile alanı ekle, onay dosyasını kendin oluştur. Codex'te betik
  `SKILL.md`'nin yanına kopyalanır; Codex kullanıcıları `codex/` kurulumunu yeniler.
- **Doküman/Altyapı:** `build-codex.py` skill klasöründeki yardımcı dosyaları Codex çıktısına kopyalar ve
  `${CLAUDE_PLUGIN_ROOT}/skills/<ad>/` yolunu skill klasörüne çevirir. `test_second_opinion.py` (sahte agy ile)
  CI'a eklendi; `deny` kuralları gerçek agy 1.5.30 ile bir test reposunda denendi: `.env`, `.git/config`, `~/.ssh`, shell, yazma ve `edit_file`
  engellendi, alt agent'lar da kurallara uydu; `search_web` kapatılamıyor. `second-opinion-not-overused` eval vakası (henüz
  koşulmadı). `SECURITY.md` veri çıkışını ve onay sınırını, profil şablonu, `docs/prompts`, `agent-requirements` ve
  `inventory` yeni alanı ve skill'i anlatır.

## 1.2.1 – 2026-12-04 ([#32](https://github.com/kadirguloglu/kg-devkit/pull/32))
- **Düzeltilen:** `install-codex.sh` agent TOML'larını sembolik bağ yerine kopya olarak kurar. Codex (0.172.0) sembolik
  bağlı agent'ı yüklemiyordu (`agent type is currently not available`); betikle kurulan Codex agent'larının hiçbiri
  çağrılamıyor, ana oturum genel amaçlı alt-agent'a düşüyordu. Betik bu repoya işaret eden eski bağları kopyaya çevirir;
  kopyalar `git pull` ile güncellenmez, güncellemeden sonra betiği yeniden çalıştır. Skill'ler bağ olarak kalır.
- **Doküman/Altyapı:** `docs/analysis/13`'e `aso-audit` canlı denemesi (ASO-1: ekilen 12 sorunun 10'u, doğru uzman
  sırası), Codex denemesi (K-13) ve gerçek bağlam ölçümü (CTX-1: çekirdek ~2.600, ASO ~960, SEO ~1.440 token;
  `plugin details` tahmini ~%20 düşük) eklendi; README'deki token rakamları ölçümle güncellendi.

## 1.2.0 – 2026-12-04 ([#31](https://github.com/kadirguloglu/kg-devkit/pull/31))
- **Eklenen:** `kg-devkit-seo:seo-release-reviewer`: web sitesi diff'ini indeksleme gerilemesi (robots/`noindex`, canonical,
  hreflang, sitemap, redirect/durum kodu, render, JSON-LD) için salt-okuma inceler ve `VERDICT` verir. Varsayılan gate onu
  zorunlu kılmaz; profilin `Finish gate` alanı adlandırırsa zorunlu olur.
- **Eklenen:** `/kg-devkit-aso:aso-audit`: ASO denetimi veya listeleme yenilemesi için gereken uzmanları bağımlılık
  sırasıyla (arama → metin ve görsel paralel → `aso-release-reviewer`) çağıran ana oturum akışı.
- **Eklenen:** `references/seo-evidence-collection.md` ve `references/aso-evidence-collection.md`: agent'lar sayfa
  çekemediği için ana oturum herkese açık site/mağaza kanıtını (robots, sitemap, ham HTML ve başlıklar; Apple lookup API,
  Play sayfası) repo dışında tarihli bir klasöre bir kez toplar. `seo-audit` ve `aso-audit` bu adımı kullanır.
- **Eklenen:** ASO için 4, `seo-release-reviewer` için 2 eval vakası; `seo-local-hreflang` gerçek `<head>` etiketleriyle
  kararlı hale geldi.
- **Değişen:** `aso-lead` raporu uzmanları ana oturumun çağırdığını açıkça söyler ve reklam harcamasını planlamaz.
- **Değişen:** `seo-lead` ve `seo-audit` geliştirici değişiklikleri diff olunca `seo-release-reviewer`'ı önerir;
  `seo-technical-specialist` yayın öncesi diff incelemesini kapsam dışı sayıp reviewer'a bırakır.
- **Değişen:** SEO ve ASO sözleşmeleri agent'ların sayfa çekemediğini ve canlı kanıtın ana oturumdan veya kullanıcıdan
  geldiğini söyler; tüm SEO/ASO agent'ları bu kuralı görür.
- **Doküman/Altyapı:** `finish-gate-default.md` isteğe bağlı plugin reviewer'larının varsayılan tabloda zorunlu
  olmadığını, profil şablonu ve `docs/prompts` bunların yalnız `Finish gate`'te adlandırılırsa zorunlu olduğunu söyler.
  Codex kullanıcıları yeni agent ve skill için `codex/` kurulumunu yeniler.
- **Doküman/Altyapı:** `lint_plugin.py` SEO/ASO sözleşmelerindeki `last verified` tarihini denetler: 90 günde uyarı,
  180 günde hata (CI kırmızı kalır, tablo yeniden doğrulanıp tarih güncellenene kadar).

## 1.1.0 – 2026-12-04 ([#30](https://github.com/kadirguloglu/kg-devkit/pull/30))
- **Eklenen:** `plugins/kg-devkit-aso/references/aso-report-contract.md`: altı ASO agent'ının ortak kanıt, huni, deney ve
  güvenlik kuralları ile 2026-12-04'te doğrulanmış Apple/Google Play gerçekleri (Apple anahtar kelime alanı 100 bayt, özel
  ürün sayfaları organik aramada, Play'de "conversion rate" yerine tekil tıklama/CTR). ASO için iki eval vakası.
- **Eklenen:** `seo-report-contract.md`'ye tarihli "Search facts" bölümü (FAQ rich result kalktı, CWV eşikleri, AI özellikleri
  için Google rehberi ve `llms.txt`, Search Console AI ayarı ve raporu, spam politikaları, hreflang, GSC/GA4 veri sınırları).
- **Değişen:** 29 plugin agent'ının metni sadeleşti (ASO ~%42 kısa; profil, rapor dili ve `STATUS` cümleleri tek biçim).
  Reviewer'lara yeni kontroller: nesne ve özellik düzeyi yetki (BOLA/BOPLA), istisnada fail-open, Action'ların tam SHA'ya
  sabitlenmesi, `pull_request_target`, yayın yaşı/cooldown, OIDC trusted publishing, expand/contract ve çevrimiçi indeks,
  RFC 9457/9745, sınırlı metrik etiketleri, otomatik memoization derleyicisinde elle memo yalnız ölçülmüş sorunda.
  Mevcut projelerde yeni bulgular çıkabilir; profil alanı değişmedi.
- **Değişen:** `seo-technical-specialist` artık `FAQPage`'i rich result için önermez.
- **Değişen:** Codex agent'ları andıkları SEO/ASO sözleşmesini TOML'un sonunda tam metin olarak taşır (eskiden SEO için tek
  cümlelik özet).
- **Düzeltilen:** Codex'te `sandbox_mode = "read-only"` güvence değildir: alt-agent ana oturumun sandbox'ını devralır
  (codex-cli 0.172.0 deneyi). Güvence isteyen Codex kullanıcısı oturumu `-s read-only` başlatır; doküman buna göre düzeltildi.
- **Doküman/Altyapı:** `lint_plugin.py` bilinmeyen/plugin'de desteklenmeyen frontmatter alanlarını ve agent gövdesindeki
  `${CLAUDE_PLUGIN_ROOT}` yollarını denetler. Bakım agent'larının tam okuma kuralı kısaldı; `kit-agent-linter` mekanik
  kontrolleri `lint_plugin.py`'ye bırakır. Analiz: `docs/analysis/14-agent-compression-analysis.md`.

## 1.0.2 – 2026-12-04 ([#29](https://github.com/kadirguloglu/kg-devkit/pull/29))
- **Eklenen:** `verify-change` hatırlatma kancası (`hooks/verify_reminder.py`, Stop). Ana oturum git deposundaki dosyaları
  değiştirip son `verify-change` çalıştırmasından sonra durursa, model ya `verify-change`'i çalıştırır ya da neden
  atlandığını tek satırla söyler; aynı düzenlemeler için bir kez. Gerekçe: skill denemelerde ve gerçek transkriptlerde
  (~446 düzenleme, kendiliğinden 0 çağrı) model tarafından kendiliğinden çağrılmadı. Kapatmak için `KG_VERIFY_REMINDER=off`.
  `scripts/test_verify_reminder.py` (13 test) CI'da çalışır.
- **Değişen:** `agent_run_log.py --summary`, boş `agent_type` ile gelen iç/yerleşik alt-agent durmalarını adsız boş bir satır yerine
  `(adsız: yerleşik/iç)` satırında gösterir.
- **Doküman/Altyapı:** `docs/analysis/13` gerçek kullanım kaydından ilk ölçümle güncellendi (36 reviewer durması: 29 `PASS`, 7 `FAIL`).
- **Doküman/Altyapı:** Kabuk gerektiren iki eval vakası (`guard-*`) macOS'un yerleşik sandbox'ında koşuldu ve geçti; `seo-audit`'in
  uzman seçimi yeni metinle canlı denendi (SEO-3). Sonuçlar `docs/analysis/13`'te.

## 1.0.1 – 2026-12-04 ([#28](https://github.com/kadirguloglu/kg-devkit/pull/28))
- **Doküman/Altyapı:** Sürüm workflow'u (`bump-version.py`) CHANGELOG'daki ilk `## Yayınlanmadı` başlığını
  `## X.Y.Z – YYYY-MM-DD ([#N](…))` olarak çevirip sürüm commit'ine ekler; böylece sürüm başlıkları artık eksik kalmaz
  (`scripts/test_bump_version.py` CI'da çalışır).
- **Doküman/Altyapı:** Bu repodaki `kit-review-gate` kancası `plugin.json` dosyalarındaki yalnız sürüm satırı değişikliğini
  (sürüm botu) değişiklik saymaz.

## 1.0.0 – 2026-12-04 ([#27](https://github.com/kadirguloglu/kg-devkit/pull/27))
- **Kırıcı:** ASO ve SEO ekipleri ayrı plugin'lere taşındı. `kg-devkit` artık yalnız çekirdeği (15 agent, 9 skill, kancalar)
  içerir; ASO agent'ları `kg-devkit-aso`, SEO agent'ları ile `seo-audit` `kg-devkit-seo` plugin'indedir. Bunları kullananlar
  güncellemeden sonra `claude plugin install kg-devkit-aso@kg-devkit` / `kg-devkit-seo@kg-devkit` ile kurmalıdır. Adlar
  değişti: `kg-devkit:aso-*` → `kg-devkit-aso:aso-*`, `kg-devkit:seo-*` → `kg-devkit-seo:seo-*`, `/kg-devkit:seo-audit` →
  `/kg-devkit-seo:seo-audit`; bu adları anan profil, `CLAUDE.md` veya betikler güncellenmelidir. Gerekçe: ASO/SEO
  kullanmayan projede her oturuma giren bağlam ~4.006'dan ~2.191 token'a iner (`plugin details` tahmini). Codex kurulumu
  değişmez: `codex/` üç ekibi birlikte içerir ve çıktı bayt bayt aynıdır.
- **Değişen:** Sonuç satırı kancası (`require_outcome.py`) ve güvenlik kancasının "kit agent'ı commit/push yapmaz" kuralı (`guard-infra.py`) `kg-devkit-aso:` ve `kg-devkit-seo:` agent'larını da kapsar
  (ör. `aso-release-reviewer` `VERDICT:` satırı olmadan bitirirse bir kez geri çevrilir). Üç plugin aynı sürümü taşır;
  `bump-version.py` hepsini birlikte artırır, `lint_plugin.py` sürüm eşitliğini, marketplace kaydını ve ad benzersizliğini denetler.
- **Değişen:** `seo-audit` birden fazla dil veya bölge hedefleyen sitede `seo-local-international-specialist`'i seçer.
  `seo-lead` yalnız büyük kapsamda (çok sayfa/pazar, çelişen bulgular, başkalarının uygulayacağı yol haritası) istenir;
  küçük sitede birleştirmeyi ana oturum yapar ve bunu raporda söyler. Gerekçe: iki canlı denemede (`docs/analysis/13`, SEO-1/SEO-2)
  ana oturum zaten böyle davrandı ve çok dilli sitede uluslararası uzmanı atladı.
- **Doküman/Altyapı:** Bu repodaki `kit-review-gate` Stop kancası, yeni oturumda yalnız pull/merge ile gelen (zaten bir uzak dalda
  bulunan) commit'ler için bakım agent'larını yeniden istemez; aynı oturumda atılan ve push edilmemiş commit'ler yine istenir.
  `scripts/test_kit_review_gate.py` (8 test) CI'da çalışır. Plugin kullanıcısını etkilemez.
- **Doküman/Altyapı:** `docs/analysis/13` SEO deneyleri ve v0.11.0 bağlam ölçümüyle (~4.006 token) güncellendi; README'de
  yinelenen model satırı kaldırıldı; eksik 0.10.0–0.11.0 günlük başlıkları eklendi.

## 0.11.0 – 2026-11-20 ([#26](https://github.com/kadirguloglu/kg-devkit/pull/26))
- **Eklenen:** Sekiz salt-okuma web SEO agent'ı (`seo-lead` ve yedi uzman), çok aşamalı denetimler için `seo-audit` skill'i ve ortak SEO rapor sözleşmesi. Kanıt, belirsizlik, öncelik, handoff, SEO/ASO ayrımı ve developer handoff'u belgelenmiştir.
- **Eklenen:** İsteğe bağlı `SEO` project profile alanı; profilde bulunmasa da çalışma eldeki kanıtla sürer. SEO için sekiz davranış eval vakası ve senaryo kapsama haritası.
- **Doküman/Altyapı:** README, agent gereksinimleri, inventory ve iki profile prompt'u SEO takımı için güncellendi; Codex çıktısı üretim script'iyle oluşturulur.

## 0.10.1 – 2026-11-20 ([#25](https://github.com/kadirguloglu/kg-devkit/pull/25))
- **Doküman/Altyapı:** Profil prompt'ları projeden çıkarılan bulguları yazmadan önce kullanıcıya doğrulatır.

## 0.10.0 – 2026-11-20 ([#24](https://github.com/kadirguloglu/kg-devkit/pull/24))
- **Eklenen:** Apple App Store ve Google Play için altı salt-okuma ASO agent'ı (kapsam, arama, yerelleştirme, kreatif, büyüme analizi ve bağımsız mağaza incelemesi) ve Codex karşılıkları.
- **Eklenen:** İsteğe bağlı `ASO` project profile alanı; profilde bulunmasa da çalışma eldeki kanıtla sürer.
- **Doküman/Altyapı:** README, agent gereksinimleri, inventory ve iki profile prompt'u ASO takımı için güncellendi.

## 0.9.0 – 2026-11-11 ([#22](https://github.com/kadirguloglu/kg-devkit/pull/22))
- **Değişen:** Güvenlik kancası (`guard-infra.py`) yeniden yazıldı: komutu belirteçlere ayırır. Artık onaya düşenler:
  fiilden önce bayrak taşıyan komutlar (`helm -n prod uninstall`, `terraform -chdir=… destroy`, `docker --context prod compose up`),
  çok satırlı `kubectl`, `bash -c`/`ssh`/`$(…)` içindeki komutlar, bulut secret okuma (`aws secretsmanager get-secret-value`,
  `gcloud secrets versions access`, `az keyvault secret show`, `vault`, `sops`), bulut `stop/deploy/sync` işlemleri, Prisma/Alembic/
  Django/Rails/Flyway migration'ları, `helmfile`/`pulumi`/`argocd`/`flux`/`ansible-playbook`, `git push --force`, `git reset --hard`,
  `git clean -f` ve secret görünümlü dosyanın `git add` edilmesi. Artık sorulmayanlar: tırnak içinde geçen komut adları
  (`grep 'kubectl apply'`, commit mesajları), bayrak değerleri (`-l run=api`), `--help`, `--dry-run=client`, `gcloud run … describe`
  gibi salt-okuma komutları. Onay mesajında komutu çalıştıran agent yazar. Bir kit agent'ının içinden gelen
  `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` de onaya düşer (agent'lar commit atmaz; ana oturumun commit'i etkilenmez). `KG_GUARD_LOCAL_COMPOSE=allow` yerel
  `docker compose` onayını, `KG_GUARD_DISABLE=git,migrate,deploytools` adı verilen grupları kapatır. Kancaya 5 sn zaman aşımı
  ve `python` yedeği eklendi. Etkileşimsiz çalışmada (`claude -p`, `dontAsk`) onay isteyen komut reddedilir: migration,
  force-push veya `reset --hard` çalıştıran otomasyonlar onayı etkileşimli vermeli ya da ilgili grubu `KG_GUARD_DISABLE` ile kapatmalıdır.
- **Değişen:** Agent'ların "çalışmaya başladım / çalışmam tamamlandı" satırları Claude'da kaldırıldı; yerine her agent
  çalıştırmasını model bağlamına girmeden `agent-runs.jsonl` dosyasına yazan `agent_run_log.py` kancası geldi (yalnız olay, oturum ve
  agent kimliği/türü, izin modu, zaman, `VERDICT`/`STATUS`; özet için `--summary`; `KG_AGENT_LOG=off` kapatır). Bu satırlara bakan
  betik veya alışkanlık varsa kayıt dosyasına geçmelidir. Codex çıktısında satırlar korunur.
- **Değişen:** `verify-change` artık model tarafından da çağrılabilir (Claude ve Codex; yetki vermez, ama iş bitiminde
  kendiliğinden çalışıp gate'in tetiklediği reviewer'ları çağırabilir, bu süre ve maliyeti artırabilir). `scope-advisor` yalnız
  profilde `Scope mechanisms` varken ve istek limit/varsayılan/kural/format/izin/bildirim değiştirirken çağrılır (profilsiz
  çağrılırsa mekanizmaları kodda kendisi arar); kullanıcıya sorulacak soruyu raporunun sonunda `ACTION FOR MAIN SESSION`
  bloğuyla verir. `devops-engineer` açıklaması "rollback planlama" yerine salt-okuma teşhisi anlatır ve `live-check`/`rollback`
  skill'lerine yönlendirir.
- **Değişen:** Agent'lar profili bağlamda görüyorsa `AGENTS.md`/`CLAUDE.md` dosyasını yeniden okumaz. **Yapılacak:** repoda hem
  `AGENTS.md` hem `CLAUDE.md` varsa ve profil `AGENTS.md`'deyse `CLAUDE.md`'ye `@AGENTS.md` satırını ekle; yoksa profil görünmez.
- **Eklenen:** `require_outcome.py` kancası: `VERDICT:` satırı olmadan biten reviewer'ı ve `STATUS:` satırı olmadan biten yazar
  agent'ı bir kez geri çevirip satırı ister (`KG_REQUIRE_OUTCOME=off` kapatır).
- **Eklenen:** Profilde `Finish gate` yoksa `release`, `verify-change` ve `add-migration` kit'in varsayılan gate tablosunu
  kullanır (`references/finish-gate-default.md`); reviewer'lara kanıt tek pakette, dosya yoluyla ve aynı turda verilir
  (`references/review-packet.md`). Reviewer `description`'ları çağıranın vereceği girdiyi söyler; diff verilmeyen reviewer
  `NEEDS: diff` + `VERDICT: UNCLEAR` döner (reviewer'ı diff vermeden çağıran özel akışlar gate'te takılır). Yazar agent'lar raporu
  `STATUS: DONE/PARTIAL/BLOCKED` satırlarıyla bitirir; developer agent'lar var olmayan API/sembol kullanmadan önce varlığını doğrular.
- **Eklenen:** `rules/` altındaki üç kural plugin içinde `test-discipline`, `docs-maintenance`, `ops-safety` skill'leri olarak da
  gelir (kurallardan üretilir); ayrı symlink kurulumu artık isteğe bağlıdır (kuralları `~/.claude/rules` altına bağladıysan çift
  yüklenmemesi için `install-claude-rules.sh --uninstall` ile kaldırabilirsin). `kg-ops-safety` secret okuma yasağına onaylı
  `devops-operator` işlemi istisnası eklendi. `tenant-security-reviewer` girdi işleme
  (enjeksiyon, XSS), gömülü secret ve kriptografi maddelerini de inceler ve kiracısız projelerde de kullanılır.
- **Düzeltilen:** `rollback`, model tarafından yüklenemeyen `/kg-devkit:live-check` yerine o skill'in dosyasını okur.
  `browser-test` sonucu bekleyerek çalışır (`background: false`); servis başlatma komutu reddedilirse agent `STATUS: BLOCKED`
  döner. Skill'lere "profil sınır ekleyebilir, skill'deki sınırı kaldıramaz" kuralı eklendi. `frontend-browser-tester` için
  `maxTurns: 100`; `live-check` sırasında `Edit`/`Write` araçları kapalı.
- **Doküman/Altyapı:** `sync-claude-codex.py` yazma adımını bölünmez yapar: `--watch` sırasında Ctrl+C çıktılar ile manifest arasına
  girerse `.codex/` tutarsız kalıyordu (CI'da ara sıra kırılan `--watch` testinin nedeni).
- **Doküman/Altyapı:** `scripts/lint_plugin.py` (agent/skill mekanik kuralları, CI), genişletilmiş kanca testleri (242 komut
  örneği, uçtan uca, süre sınırı, sonuç satırı kancası), `plugins/kg-devkit/evals/` altında beş davranış testi vakası, `plugin.json`'a lisans/depo/anahtar
  kelimeler. Mimari analiz raporları `docs/analysis/` altında.

## 0.8.9 – 2026-11-09 ([#21](https://github.com/kadirguloglu/kg-devkit/pull/21))
- **Düzeltilen:** `release` commit öncesinde nihai staged dosyaları ve diff'i denetler; `git add -n` ile zaten
  stage edilmiş secret dosyalarını güvenli saymaz. Eksik deploy hedefi veya geçmeyen zorunlu review ile ilerlemez.
  `rollback` hedef digest/kaynak commit/revision eşlemesi, başarılı release ve uygulanan şema kanıtı ister;
  hedefi belirtmeyen undo kullanmaz, çalışan image'ları doğrular ve migration geçmişini körlemesine revert etmez.
  `live-check` timeout, restart ölçüm karşılaştırması ve beklenen DNS topolojisini kullanır. Migration şema geri
  dönüşü ile veri kurtarmayı ayırır; reviewer tetikleyicileri Finish gate'ten gelir. İlk commit için doğrulama ve
  tarayıcı hedef seçimi düzeltildi; Codex tarayıcı hedef ayrımı kaynak skill ile eşlendi.
- **Doküman/Altyapı:** Deploy/sağlık değerleri profil şablonu ve iki tüketici prompt'unda `Production` altında
  birleştirildi; eski `Release` değerleri yalnız Production'da eksikse kullanılır, çelişki netleştirilir.
  Rollback migration dizinini `Persistence`'dan okur; runbook'ta aranacak kanıt yöntemleri belgelendi.

## 0.8.8 – 2026-11-09 ([#20](https://github.com/kadirguloglu/kg-devkit/pull/20))
- **Doküman/Altyapı:** `.claude` altındaki dört bakım agent'ı ve `Stop` kancası için yerel `.codex` karşılıkları
  eklendi. `scripts/sync-claude-codex.py`, tek seferlik dönüşüm, `--check` ve bir saniyelik `--watch` modlarıyla
  kaynak değişikliklerini aktarır; özel Codex dosyalarını korur, elle değiştirilmiş çıktıda veya desteklenmeyen
  Claude ayarında hata verir. `build-codex.py` bakım çıktısını da günceller/denetler; dönüşüm ve kanca testleri
  CI'a eklendi. Codex bakım agent'ları oturum modelini devralır; üçü salt-okuma, prompt güncelleyen agent
  `workspace-write` kullanır. Codex kancası normal proje/kanca güven onayına bağlıdır ve Claude'dan ayrı durum
  tutar; reviewer başarısını doğrulamaz. Bakım araçları global kuruluma girmez; tüketici profil gereksinimleri değişmez.

## 0.8.7 – 2026-11-09 ([#19](https://github.com/kadirguloglu/kg-devkit/pull/19))
- **Düzeltilen:** Skill netleştirmeleri: `rollback` birden çok workload'ı tek tek geri alırken oluşan karışık sürüm penceresini plana ve hedef tag uyumluluk kontrolüne ekledi; `browser-test` hedef argümanında dosya yolu ile serbest notu ayırt eder (yol yoksa not sayılır); `add-migration` tekrar eden son satırı kaldırıp adı ilk cümleye taşıdı.

## 0.8.6 – 2026-11-09 ([#18](https://github.com/kadirguloglu/kg-devkit/pull/18))
- **Doküman/Altyapı:** Yeni bakım agent'ı `kit-prompt-sync` (`.claude/agents/`, plugin'e girmez): profil gereksinimi değişince yalnız
  `docs/prompts/generate-project-profile.md` ve `docs/prompts/project-readiness-report.md` dosyalarını günceller. `Stop` kancası
  `plugins/kg-devkit/`, `rules/`, `docs/project-profile-template.md` veya `docs/agent-requirements.md` değişince onu da ister (yalnız bu repoda).
  Tam taramada bulunan sapmalar giderildi: README kanca özetine `tofu`/`oci` eklendi, `test_guard_infra.py`'ye eksik fiiller için 15 onay örneği
  eklendi, `observability-reviewer` satırına `Rule docs` eklendi (`agent-requirements.md` ve hazırlık raporu prompt'u).
  Dört bakım agent'ına da "Tam okuma (zorunlu)" kuralı eklendi: baktıkları veya değiştirecekleri dosyaların tüm satırlarını okumadan bulgu, hüküm veya düzenleme yapmazlar; tam okuyamazlarsa dosyayı "doğrulanmadı" bildirir (raporda "doğrulanmadı"; `kit-doc-sync` ve `kit-agent-linter` `VERDICT: UNCLEAR` verir), düzenlemez; okuması yasak dosyalar (secret) için geçerli değildir. `kit-agent-linter` bu paragrafı denetler (plugin agent'ları bundan etkilenmez).
  Çakışma giderildi: `kit-doc-sync` artık `docs/prompts/*` içeriğini denetlemez (yalnız sürüm/bağlantı), içeriğin tek sahibi `kit-prompt-sync`.

## 0.8.5 – 2026-11-07 ([#17](https://github.com/kadirguloglu/kg-devkit/pull/17))
- **Değişen:** `generate-agent-requirements.md` kaldırıldı; yerine `project-readiness-report.md`: tüketici projede çalışıp "bu proje için hangi agent/skill
  HAZIR / ÇIKARIM / DURUR / UYGULANAMAZ" raporu verir (matris prompt'a gömülü, kit iç yapısı girmez). Eski prompt agent dosyalarının repoda olduğunu
  varsaydığı için tüketici projede kit'in iç yapısını döküyordu. `kit-doc-sync` gömülü matrisin `agent-requirements.md` ile uyumunu denetler.

## 0.8.4 – 2026-11-07 ([#16](https://github.com/kadirguloglu/kg-devkit/pull/16))
- **Doküman/Altyapı:** `generate-project-profile.md` prompt'u kendi içinde eksiksiz: profil şablonu prompt'un içine gömüldü, kg-devkit reposundaki
  dosyalara ihtiyaç duymadan başka projede kopyala-yapıştır çalışır.
  `kit-doc-sync`, gömülü şablonun `docs/project-profile-template.md` ile aynı kalmasını da denetler.

## 0.8.3 – 2026-11-07 ([#15](https://github.com/kadirguloglu/kg-devkit/pull/15))
- **Doküman/Altyapı:** `docs/prompts/` altındaki iki prompt soru-cevap akışına çevrildi: önce repo/mevcut doküman taranır, cevabı bulunanlar
  sorulmaz, yalnız belirsiz/bulunamayan noktalar (en çok 4'lü gruplar) kullanıcıya sorulur. Gereksinim prompt'u artık skill'leri ve kuralları da
  kapsar; `agent-requirements.md`'ye Skill tablosu, profil şablonuna `Production` altında bulut CLI kimlik ve rollback komutu eklendi.

## 0.8.2 – 2026-11-06 ([#14](https://github.com/kadirguloglu/kg-devkit/pull/14))
- **Düzeltilen:** `Stop` kancasının özeti artık `origin/main`'e göre diff'ten değil, bakılan klasörlerdeki izlenen dosyaların içeriğinden
  hesaplanır; dal veya `origin/main` ilerlemesi (ör. PR merge'ü) boşuna tetiklemez. Özet yoksa (yeni klon) başlangıç HEAD'deki
  commit'li içeriktir.

## 0.8.1 – 2026-11-06 ([#13](https://github.com/kadirguloglu/kg-devkit/pull/13))
- **Değişen:** `dependency-supply-chain-reviewer` modeli `sonnet` → `opus` (diğer güvenlik reviewer'larıyla aynı katman). Agent log satırları profilin rapor dilini izler (Türkçe dışıysa aynı iki satır o dilde); altı reviewer'a ortak
  "profil farklı geçme ifadesi adlandırırsa onu da yaz" kuralı, `database-reviewer` ve `tenant-security-reviewer`'a "Do not spawn agents"
  eklendi; bu ikisindeki alan-özel ifadeler (finansal hesap, silinmiş kullanıcı kimliği, para/yükleme temizliği) profile bırakıldı;
  `dependency-supply-chain-reviewer` CI sınırı netleştirildi (pinleme/güven/secret; workflow mantığı `devops-engineer`'da).
  `build-codex.py`'den artık gereksiz `kg-devkit:` önek kuralı kaldırıldı.
- **Doküman/Altyapı:** `.claude/settings.json` `Stop` kancası (`.claude/hooks/kit-review-gate.py`): kit kaynakları değişince
  `kit-agent-linter` ve `kit-doc-sync` çalıştırılmasını ister; kaynak değişip `CHANGELOG.md` değişmediyse `kit-release-notes` da istenir; özet agent başına ve dosya içeriğine bağlıdır (kanca betiği düzenlemesi ve commit yeniden tetiklemez) (yalnız bu repoda).

## 0.8.0 – 2026-11-06 (öneri: `[minor]`)
- **Eklenen:** 4 salt-okuma reviewer agent'ı: `api-contract-reviewer` (opus; kırıcı API değişikliği ve backend/frontend sözleşme sapması),
  `dependency-supply-chain-reviewer` (bağımlılık, lockfile, lisans, CI action tedarik zinciri), `performance-reviewer` (uygulama/UI performansı;
  şema ve sorgu `database-reviewer`'da kalır) ve `observability-reviewer` (log/metrik/trace, log'a hassas veri sızması, yutulan hatalar).
  Hepsi `VERDICT: PASS/FAIL/UNCLEAR` ile biter; Codex çıktısı üretildi.
- **Değişen:** Project profile şablonuna `API contract`, `Dependencies`, `Performance`, `Observability` alanları eklendi
  (şablon, profil üreten prompt ve `agent-requirements.md` güncellendi). Agent sayısı 11 → 15.

## 0.7.0 – 2026-11-06 (öneri: `[minor]`)
- **Değişen:** Güvenlik kancası kapsamı genişledi: `docker`/`docker compose`, `dotnet ef database update|drop`, bulut CLI'ları
  (`doctl`, `gcloud`, `az`, `oci`, `aws`) ve `kubectl exec|port-forward|run|expose|config use-context` onaya düşer. Kanca testleri
  genişletildi. Sınırlar README/`inventory.md`'de belgelendi (yalnız Bash metni, fail-open).
- **Düzeltilen:** `add-migration`, `live-check` ve `rollback` skill'leri ORM ve orkestratör-nötr yazıldı (EF Core ve DigitalOcean örnekleri
  kaldırıldı/örneğe çevrildi); `live-check` kancayı atlatan `k()` kısayolunu önermiyor. Test betiği plugin dizininde `__pycache__` oluşturmuyor.

## 0.6.4 – 2026-11-06 ([#9](https://github.com/kadirguloglu/kg-devkit/pull/9), [#10](https://github.com/kadirguloglu/kg-devkit/pull/10))
- **Doküman/Altyapı:** `CODEOWNERS` ve `SECURITY.md` eklendi; `main` ruleset ile korundu. `bump-version`, ruleset'i geçmek için
  `BUMP_TOKEN` (yönetici fine-grained jetonu) ile push eder.

## 0.6.3 – 2026-11-06 ([#8](https://github.com/kadirguloglu/kg-devkit/pull/8))
- **Doküman/Altyapı:** `CHANGELOG.md` eklendi.

## 0.6.2 – 2026-11-06 ([#7](https://github.com/kadirguloglu/kg-devkit/pull/7))
- **Doküman/Altyapı:** Repo içi bakım agent'ları eklendi (`.claude/agents/`: `kit-doc-sync`, `kit-agent-linter`,
  `kit-release-notes`; plugin'e ve Codex çıktısına girmez).
- **Düzeltilen:** `docs/inventory.md` skill yetkileri ve tek müşterili proje kapsamı düzeltildi; `agent-requirements.md`
  `tenant-security-reviewer` satırı agent metniyle eşlendi; hook testleri tüm korunan fiilleri kapsıyor (45 örnek);
  `backend-test-developer` ve `devops-operator` description'larına "ne için değil" eklendi.

## 0.6.1 – 2026-11-06 ([#6](https://github.com/kadirguloglu/kg-devkit/pull/6))
- **Doküman/Altyapı:** README'den sabit sürüm kaldırıldı; kanca, model katmanları ve sürümleme anlatıldı.
- **Düzeltilen:** Yanlışlıkla izlenen `__pycache__` dosyası çıkarıldı, `.gitignore` eklendi.

## 0.6.0 – 2026-11-06 ([#5](https://github.com/kadirguloglu/kg-devkit/pull/5))
- **Doküman/Altyapı:** `docs/prompts/` altındaki iki prompt model, kanca, `Hard limits`, `Persistence` alanları ve
  iddia doğrulamasını kapsayacak şekilde güncellendi.

## 0.5.0 – 2026-11-06 ([#4](https://github.com/kadirguloglu/kg-devkit/pull/4))
- **Eklenen:** Claude'a özgü PreToolUse güvenlik kancası (`hooks/guard-infra.py`): canlı `kubectl`/`oc`/`helm`/`terraform`
  değişikliklerini ve secret okumayı kullanıcı onayına düşürür (bloklamaz). Codex'te yoktur.
- **Değişen:** `database-reviewer`, `tenant-security-reviewer`, `devops-operator` `opus` modeline geçti. Yazan agent'lar
  profildeki `Hard limits` bölümünü okur (yalnız kısıt ekler). EF Core'a özgü ifadeler `Persistence` profil girdisine
  bağlandı (ORM, migration artefaktları, filtre bypass API'leri). `engineering-software-architect` sabit başlıklarla yanıt verir.
- **Düzeltilen:** Codex çıktısında `kg-devkit:database-reviewer` öneki kaldırıldı.
- **Kullanıcının yapması gerekenler:** zorunlu bir şey yok; isteğe bağlı olarak `AGENTS.md` profilinde `Persistence` ve
  `Hard limits` alanlarını doldur. Profilde `kubectl`/`helm`/`terraform` değişikliklerini "onaysız çalışır" diye yazdıysan kaldır.

## 0.4.1 – 2026-11-06 ([#3](https://github.com/kadirguloglu/kg-devkit/pull/3))
- **Eklenen:** `main`'e her push'ta plugin sürümünü otomatik artıran iş akışı (`bump-version.yml`, `scripts/bump-version.py`).

## 0.4.0
- İlk kayıtlı sürüm: 11 agent, 6 skill, 3 kural, Claude plugin + marketplace ve Codex çıktısı.
