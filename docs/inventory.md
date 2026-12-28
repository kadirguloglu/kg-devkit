# Tasarım notları

kg-devkit, bir .NET + React çok kiracılı projede kullanılan agent, skill ve kuralların projeden bağımsız hale getirilmiş
halidir. Projeye özgü bilgi (komutlar, yollar, cluster adları, kural belgeleri) dosyalara gömülmez; her repo bunu kendi
`AGENTS.md` dosyasındaki `## Project profile` bölümünde verir ([şablon](project-profile-template.md)).

## Ne nerede

Claude'da üç plugin aynı marketplace'ten ayrı kurulur ve aynı sürümü taşır: `kg-devkit` (çekirdek: 17 agent, 12 skill, kancalar), `kg-devkit-aso` (5 ASO agent'ı, `aso-audit`, ASO rapor sözleşmesi ve kanıt toplama rehberi, ASO eval'leri) ve `kg-devkit-seo` (8 SEO agent'ı, `seo-audit`, SEO rapor sözleşmesi ve kanıt toplama rehberi, SEO eval'leri). Bölmenin amacı, ASO/SEO kullanmayan projede sürekli bağlamı azaltmaktır (v0.11.0 tek plugin ~4.006 token; çekirdek ~2.191, ASO ~783, SEO ~1.049). Codex çıktısı (`codex/`) üçünü tek kurulumda birleştirir; agent ve skill adları plugin'ler arasında benzersiz olmalıdır (`build-codex.py` ve `lint_plugin.py` denetler). SEO web arama ekibi ASO listing ekibinden ayrıdır. SEO agent'ları salt-okumadır (Codex'te talimat düzeyinde; bkz. Salt-okuma sınırı). `seo-audit` ve `aso-audit` ana oturumda yalnız gereken uzmanları seçen tekrar kullanılabilir akışlardır; SEO/ASO agent'ları sayfa çekemediği için canlı kanıtı bu akışlarda ana oturum tarihli dosyalar olarak bir kez toplar (`references/*-evidence-collection.md`). ASO ve SEO profile alanları isteğe bağlıdır.


| Tür | Kaynak | Claude | Codex |
| --- | --- | --- | --- |
| Agent (30) | `plugins/kg-devkit/agents/*.md` (17), `plugins/kg-devkit-aso/agents/*.md` (5), `plugins/kg-devkit-seo/agents/*.md` (8) | plugin, `<plugin>:<ad>` | `codex/agents/*.toml` → `~/.codex/agents` (kopya) |
| Skill (14) | `plugins/kg-devkit/skills/*/SKILL.md` (9 iş akışı + kurallardan üretilen 3 disiplin skill'i), `plugins/kg-devkit-seo/skills/seo-audit/`, `plugins/kg-devkit-aso/skills/aso-audit/` | plugin, `/<plugin>:<ad>` | `codex/skills/*` → `~/.agents/skills` (symlink), `$<ad>`; skill klasöründeki yardımcı dosya (ör. `second_opinion.py`, `init-profile` şablonları) SKILL.md'nin yanına kopyalanır |
| Ortak referans (7) | `plugins/kg-devkit/references/*.md` (3), `plugins/kg-devkit-seo/references/` (`seo-report-contract.md`, `seo-evidence-collection.md`), `plugins/kg-devkit-aso/references/` (`aso-report-contract.md`, `aso-evidence-collection.md`) | skill'ler ve agent'lar `${CLAUDE_PLUGIN_ROOT}/references/...` yoluyla okur | skill'in `references/` klasörüne kopyalanır; agent'ın andığı SEO/ASO sözleşmesi Codex TOML'unun sonuna eklenir |
| Kanca (4 betik, 4 olay) | `plugins/kg-devkit/hooks/` | çekirdek plugin ile gelir; sonuç satırı kancası `kg-devkit-aso:`/`kg-devkit-seo:` agent'larını da kapsar | yok |
| Davranış testi (27 vaka) | `plugins/kg-devkit/evals/` (13), `plugins/kg-devkit-seo/evals/` (9), `plugins/kg-devkit-aso/evals/` (5) | `claude plugin eval` (elle veya `.github/workflows/eval.yml`, elle tetiklenir) | yok |
| Kural (3) | `rules/*.md` (tek kaynak) | plugin içinde disiplin skill'i olarak; isteğe bağlı `~/.claude/rules` symlink | disiplin skill'leri olarak (`$test-discipline` vb.) |
| Repo bakım agent'ı (4) | `.claude/agents/*.md` | yalnız bu repoda | `.codex/agents/*.toml`, yalnız bu repoda |
| Repo bakım kancası | `.claude/settings.json`, `.claude/hooks/kit-review-gate.py` | yerel `Stop` kancası | `.codex/hooks.json`, `.codex/hooks/kit-review-gate.py` |

`codex/` plugin dağıtımıdır; `.codex/` bu reponun yerel bakım araçlarıdır. `scripts/build-codex.py` plugin
çıktısını üretir ve `scripts/sync-claude-codex.py` ile bakım çıktısını günceller. `--check` iki çıktıyı da
dosya yazmadan doğrular. `install-codex.sh` yalnız `codex/` altındaki dağıtımı kurar; bakım agent'larını global
olarak kurmaz.

## Ölçüm döngüsü

Kit'te bir parçanın kalıp kalmayacağına kullanım kaydı karar verir; ölçüm üç kaynaktan gelir ve hiçbiri sürekli bağlama token eklemez.

| Soru | Kaynak | Ne zaman |
| --- | --- | --- |
| Hangi agent çağrılıyor, hangi hükümle bitiyor? | `agent-runs.jsonl` (`agent_run_log.py --summary`) | sürüm öncesi |
| Hangi skill ne kadar bağlam tüketiyor, ne sıklıkta kullanılıyor? | Claude Code'un yerleşik `/skill-doctor` komutu (v2.1.252+; kit'in kancaları skill çağrısını kaydetmez) | sürüm öncesi; çıktı özeti [uygulama durumuna](analysis/13-implementation-status.md) yazılır |
| Parça davranışı gerçekten değiştiriyor mu? | `claude plugin eval --ablation with-without`: `WITH`, `W/OUT` ve fark (`Δ`); plugin'siz de 1.0 alan vaka plugin'in katkısını göstermez | yeni veya değişen agent/skill için; `.github/workflows/eval.yml` |

Kaldırma ölçütü iki koşuldan biridir: parça kullanım kaydında çağrılmıyor, ya da çağrılıyor ama yerleşik bir Claude Code
yeteneğiyle aynı sonucu üretiyor (`Δ` ≈ 0 ve elle karşılaştırmada fark yok). `correctness-reviewer` bu ikinci koşulla izlenir
(karar kaydı: [rapor 09](analysis/09-recommendations.md)). Kayıt tek kullanıcıya ve kısa bir döneme aittir; ekip kullanımında yeniden değerlendirilir.

## Tasarım kararları

- **Profil okuma:** Agent ve skill'ler önce `Project profile` bölümünü okur. Profil yoksa ASO rolleri çağıranın kanıtını
  kullanır. Diğer rollerin bu durumda nasıl çalıştığı [agent gereksinimlerinde](agent-requirements.md) açıklanır.
  Rapor dili profilden gelir (varsayılan: kullanıcının isteği).
- **Reviewer çıktısı:** tüm reviewer agent'ları (`database-reviewer`, `tenant-security-reviewer`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`, `performance-reviewer`, `observability-reviewer`, `accessibility-reviewer`, `correctness-reviewer`, `aso-release-reviewer`, `seo-release-reviewer`) raporunda tek `VERDICT: PASS / FAIL / UNCLEAR` satırı verir.
  Profil farklı bir geçti ifadesi isterse onu da yazar. `aso-release-reviewer` mağaza taslağı veya diff'i, değişen varlıkları
  ve varsa ölçüm kanıtını, `seo-release-reviewer` web sitesi diff'ini alır. Hüküm için gerekli kanıt eksikse `NEEDS:` ve `VERDICT: UNCLEAR` döner.
  İsteğe bağlı plugin'lerin reviewer'ları varsayılan gate tablosunda zorunlu değildir (plugin kurulu olmayabilir); profilin `Finish gate` alanı adlandırırsa zorunlu olur.
- **Salt-okuma sınırı:** Reviewer, danışman ve scope agent'ları Claude'da yalnız `Read, Grep, Glob` kullanır (araç listesi zorlar).
  Codex TOML'una `sandbox_mode = "read-only"` yazılır ama Codex alt-agent'ı ana oturumun sandbox'ını devralır
  (codex-cli 0.172.0 deneyi: `workspace-write` oturumunda read-only agent dosya yazdı); orada sınır talimat düzeyindedir,
  güvence için Codex oturumu `-s read-only` başlatılır.
- **ASO rolleri:** `aso-search-specialist` arama terimi haritasını ve rakip gözlemlerini,
  `aso-copy-localization-specialist` yerelleştirilmiş metinleri, `aso-creative-specialist` görsel brief ve varyant hipotezlerini,
  `aso-growth-analyst` ölçüm ve deney kararlarını, `aso-release-reviewer` bağımsız listeleme incelemesini yürütür.
  Beş rol de isteğe bağlı `ASO` profil alanı veya çağrı girdisiyle salt-okuma çalışır. Uzmanları ana oturum çağırır;
  kapsamı, öncelikleri ve birleştirmeyi `aso-audit` ile ana oturum yapar.
  Reviewer'ın bulguları danışmanlık kapsamındadır. Mobil kod, QA ve yayın sorumluluğu ilgili ekiplerdedir.
- **Yan etkili skill'ler:** `release`, `rollback`, `live-check`, `add-migration`, `browser-test`, `init-profile`, `postmortem`
  `disable-model-invocation: true` ile yalnız açıkça çağrılır; `verify-change` yetki vermediği için model iş bitiminde
  kendiliğinden de çağırabilir. `second-opinion` da model tarafından çağrılır, ama dış çağrının kapısı modelde değil
  `second_opinion.py` betiğindedir: kullanıcının repo dışındaki `~/.config/kg-devkit/second-opinion` onay dosyası
  repoya izin vermiyorsa (ortam değişkeni veya proje ayarı veremez; dosya link izlenmeden
  okunur, dosya ve klasörü kullanıcıya ait olmalı ve başkası yazamamalı), profil alanı yoksa, değer geçersizse veya `AGENTS.md`/`CLAUDE.md` çelişirse `off`;
  `ask` modunda `--confirmed` olmadan agy çalışmaz (bayrağı model verir, betik onayı doğrulayamaz); agy içinden iç içe çağrıyı
  `KG_SECOND_OPINION_DEPTH` engeller. Soru ve agy'nin okuduğu repo dosyaları Google'a gider. Sınırlar: secret taraması
  ada göredir (çalışma ağacının tamamı: yok sayılanlar, alt modüller ve iç içe repolar dahil, linkler izlenmez; her
  `.git` dizini, repo dışını gösteren linkler ve kapatılmış bir yolu gösteren repo içi linkler de okumaya kapatılır; kural
  sözdizimini bozabilecek karakter (`()*?[],`) içeren bir yol varsa çağrı yapılmaz; değişiklik kontrolündeki git global/sistem
  yapılandırmasını yüklemez;
  1000 üstünde çağrı yapılmaz); değişiklik algısı git'in
  gördüğü dosyalar ve `.git` yapılandırması/kancalarıyla sınırlıdır (yok sayılan dosyalar ve ev dizinindeki git yapılandırması dışında repo dışı görünmez); agy'nin
  `deny` kuralları gerçek agy 1.5.30 ile bir kez elle denendi (`.env`, `.git/config`, `~/.ssh`, shell, yazma ve `edit_file`
  engellendi, alt agent'lar da uydu); `search_web` kuralla kapatılamaz; `--mode plan` `--disable-slash-commands` ile etkisiz
  olduğu için kullanılmaz. agy her zaman `--remote-control` ile başlar (soru ve yanıt Antigravity panelinde görünür; prompt'un
  ilk satırı `[kg-devkit second opinion] <sorunun ilk satırı>` konuşma başlığı olur); panelden sürdürülen konuşma betiğin
  korumaları (`deny` kuralları, sandbox, süzülmüş ortam, değişiklik kontrolü) dışında kalır. Otomatik testler sahte agy iledir (`python3 scripts/test_second_opinion.py`, CI'da). Bir skill başka bir manuel skill'e `/kg-devkit:<ad>` ile değil dosya yoluyla atıf yapar
  (`rollback` → `${CLAUDE_PLUGIN_ROOT}/skills/live-check/SKILL.md`): model manuel skill'i Skill aracıyla yükleyemez. `release` çağrıldığında commit+push yetkisi verir
  (`deploy` argümanıyla ayrıca canlı deploy); `rollback` canlı geri alma için ayrıca açık onay ister; `live-check`
  salt-okumadır; `add-migration`, `verify-change` ve `browser-test` commit/push/deploy/veritabanı yetkisi vermez.
- **Skill doğrulama sınırları:** `release` son index'i denetler; dry-run stage edilmiş secret dosyalarını doğrulamaz.
  `rollback`, başarılı release ve image digest → commit/revision eşlemesini, gerçek şema uyumluluğunu ve onaylanan
  hedefle çalışan image eşleşmesini doğrular; eksik kanıtla uygulamaz. `live-check` süre sınırlı komutlar ve restart
  karşılaştırması kullanır. Deploy/sağlık değerleri `Production`'dan, migration dizini `Persistence`'dan okunur;
  eski `Release` deploy/sağlık değerleri yalnız Production'da eksikse kullanılır, çelişkide işlem durur.
- **Kapsam:** `scope-advisor` tek müşterili projede `NOT-APPLICABLE` döner ve durur; `tenant-security-reviewer` kiracı yoksa
  durmaz, düz yetki/sahiplik incelemesine geçer. Kiracı durumu profilde açık bir alandır (`Tenancy: none | multi`): alanın
  yazılmaması "doldurulmadı" ile "geçerli değil"i ayırt etmiyordu, bu yüzden `init-profile` tek müşterili repoya `none` yazar.
- **Agent kapatma:** kullanıcılar bazı agent'ların kendi projelerinde hiç çalışmamasını istedi (ör. frontend ayrı ekipte).
  Tercih profilin `Agents off` alanıdır (Claude ve Codex okur, skill'ler uyar); Claude Code'da istemcinin kendi
  `permissions.deny` `Agent(<plugin>:<ad>)` kuralı zorlar. Kit kendi kancasını yazmaz: yerleşik kural hem çağrıyı reddeder
  hem agent'ı modelin listesinden çıkarır (Claude Code 2.1.352, bir kez `--disallowedTools` ile denendi), Markdown profili
  kancada ayrıştırmak ise kırılgan olurdu. Gate'in zorunlu reviewer'ı `Agents off` ile gate'ten çıkmaz (listedeyse
  çalışamaz sayılır ve engeller); gate'in tek kaynağı `Finish gate` kalır, güvenlik incelemesi sessizce düşmez.
  Kiracısızlık bir kapatma nedeni değildir: o durum `Tenancy: none` ile söylenir.
- **Otomatik sürüm:** `main`'e her push'ta `.github/workflows/bump-version.yml`, `scripts/bump-version.py` ile
  `plugins/*/.claude-plugin/plugin.json` içindeki ortak sürümü (üç plugin birlikte) artırıp `chore(release): vX.Y.Z` commit'i atar. Varsayılan
  patch; birleştirme/commit mesajında `[minor]` veya `[major]` varsa o seviye. Aynı commit `CHANGELOG.md`'deki ilk `## Yayınlanmadı`
  başlığını `## X.Y.Z – YYYY-MM-DD` yapar (mesajda PR numarası varsa bağlantıyla; başlık yoksa CHANGELOG'a dokunmaz;
  `scripts/test_bump_version.py`, CI'da). Botun kendi commit'i yeni artış tetiklemez.
  `main`'de PR zorunlu bir ruleset olduğu için push `GITHUB_TOKEN` ile değil, repo secret'ı `BUMP_TOKEN` (yönetici hesabının
  fine-grained jetonu, yalnız bu repo, Contents: Read and write) ile yapılır; ruleset bypass listesinde **Repository admin** olmalıdır.
  Jeton süresi dolarsa `bump-version` "BUMP_TOKEN secret'ı yok/geçersiz" diye başarısız olur ve yenilenmelidir.
  Döngüyü `chore(release):` mesaj denetimi keser.
- **Altyapı kancası:** `plugins/kg-devkit/hooks/guard-infra.py` (PreToolUse/Bash) canlı ortamı değiştiren veya secret okuyan
  `kubectl/oc/helm/terraform/tofu`, `docker`/`docker compose`, migration (`dotnet ef`, Prisma, Alembic, Django, Rails, Flyway…),
  dağıtım aracı (`helmfile`, `pulumi`, `argocd`, `flux`, `ansible-playbook`…) ve bulut CLI (`doctl/gcloud/az/oci/aws`) komutlarını,
  ayrıca `git push --force`, `git reset --hard`, `git clean -f`, secret görünümlü dosyanın `git add` edilmesini ve bir kit
  agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` komutlarını onaya düşürür
  (bloklamaz, `ask`; mesajda çalıştıran agent yazar). Komut `shlex` ile belirteçlere ayrılır: tırnaklı metin komut sayılmaz,
  satır devamı ve fiilden önceki bayraklar çözülür, `bash -c`/`ssh`/`sudo`/`xargs`/`$(…)` içine girilir, `--help` ve
  `--dry-run=client` sorulmaz; ayrıştırılamayan komutta şüphede sorulur. Claude'a özgüdür; Codex'te yoktur. Sınırlar: yalnız
  Bash komut metnine bakar (kabuk kısayolu/fonksiyon, değişken, betik içi komut, `psql`, `scp/rsync` ve MCP araçları görünmez);
  `python3` yoksa `python` denenir, o da yoksa sessizce geçer (fail-open); 5 sn zaman aşımı. `KG_GUARD_LOCAL_COMPOSE=allow`
  yerel compose'u, `KG_GUARD_DISABLE=git,migrate,deploytools` adı verilen grupları kapatır. Canlıda doğrulandı (Claude Code
  2.1.322): kanca ana oturumda ve alt-agent'ta çalışır; `claude -p` ile varsayılan, `dontAsk` ve `bypassPermissions` modlarında `ask` kararı ret olarak uygulanır.
  Testler: `python3 scripts/test_guard_infra.py` (CI'da çalışır; kural listeleri, uçtan uca, ortam değişkenleri, süre sınırı,
  çalışma kaydı ve özeti, sonuç satırı kancası, handback raporu).
- **Çalışma kaydı kancası:** `hooks/agent_run_log.py` (SubagentStart/SubagentStop, eşzamansız) her agent çalıştırmasını
  `${CLAUDE_PLUGIN_DATA}/agent-runs.jsonl` dosyasına yazar: yalnız olay, oturum ve agent kimliği/türü, izin modu, zaman ve
  rapordaki `VERDICT`/`STATUS` değeri. Agent gövdelerindeki eski `Logging:` paragrafının yerini alır (Codex çıktısında paragraf
  korunur). Delegasyon sayısı, süre ve hüküm dağılımı buradan ölçülür (`--summary`; aynı agent'ın tekrar eden durmaları tek çalışma
  sayılır, son sonuç geçerlidir). `KG_AGENT_LOG=off` kapatır.
- **Sonuç satırı kancası:** `hooks/require_outcome.py` (SubagentStop, eşzamanlı) reviewer raporunda `VERDICT:`, yazar agent ve
  tarayıcı testçisi raporunda `STATUS:` satırı yoksa `decision: block` ile bir kez hatırlatır. Raporu agent dökümündeki son `SubagentHandback` çağrısından (`agent_transcript_path`, yoksa oturum dökümünden türetilen `subagents/agent-<id>.jsonl`; son 512 KB), çağrı yoksa `last_assistant_message` alanından okur (handback metni önceliklidir; çalışma kaydı kancası da aynı). Döngü olmaz: ikinci durmada
  `stop_hook_active` gelir ve kanca karışmaz. Yalnız satırın varlığını zorlar; danışman agent'a (scope-advisor) ve
  kit'in üç plugin'i (`kg-devkit`, `kg-devkit-aso`, `kg-devkit-seo`) dışındaki agent'lara dokunmaz. Yazar agent listesi testte agent dosyalarıyla eşitlenir. `KG_REQUIRE_OUTCOME=off` kapatır.
- **Doğrulama hatırlatma kancası:** `hooks/verify_reminder.py` (Stop, eşzamanlı) transkripti okur; son `verify-change`
  çağrısından (Skill aracı veya `/…verify-change` komutu) sonra proje dizini içinde ana oturumun `Edit`/`Write`/`MultiEdit`/
  `NotebookEdit` düzenlemesi varsa `decision: block` ile bir kez hatırlatır. Son düzenlemenin kimliği
  `${CLAUDE_PLUGIN_DATA}/verify-reminder.json` dosyasında oturum başına tutulur; aynı düzenlemeler için tekrarlamaz,
  `stop_hook_active` gelince karışmaz. Git deposu dışında, Bash ile yapılan değişikliklerde ve alt-agent düzenlemelerinde
  çalışmaz. Gerekçe: `verify-change` denemelerde ve gerçek transkriptlerde kendiliğinden çağrılmadı (`docs/analysis/13`, S-02).
  Testler: `python3 scripts/test_verify_reminder.py` (CI'da çalışır). `KG_VERIFY_REMINDER=off` kapatır.
- **Varsayılan gate ve devir sözleşmesi:** `references/finish-gate-default.md` profilde `Finish gate` yokken hangi değişikliğin
  hangi reviewer'ı gerektirdiğini verir (profil gate'i her zaman önceliklidir); `release`, `verify-change` ve `add-migration`
  ona düşer. `references/review-packet.md` reviewer'a verilecek kanıtı (diff dosya yoluyla, tek paket, reviewer'lar aynı turda)
  ve yazar agent'ların `STATUS` bitiş satırlarını tanımlar. Çağıranın göreceği girdi koşulu agent `description` alanındadır.
- **Disiplin skill'leri:** `rules/*.md` tek kaynaktır; `build-codex.py` bunlardan `test-discipline`, `docs-maintenance` ve
  `ops-safety` skill'lerini üretir (`--check` eşitliği denetler). Böylece kurallar yalnız plugin kurulumuyla da gelir.
- **Mekanik lint:** `scripts/lint_plugin.py` agent/skill frontmatter'ını (bilinmeyen veya plugin'de desteklenmeyen
  alanlar dahil), araç kısıtlarını, zorunlu cümleleri, skill atıflarını ve `${CLAUDE_PLUGIN_ROOT}/...` yollarını model çağrısı olmadan denetler (CI). SEO/ASO sözleşmelerindeki tarihli gerçeklerin `last verified` tarihi 90 günü geçince uyarı, 180 günü geçince hata verir: tablo resmî kaynaklarla yeniden doğrulanıp tarih güncellenene kadar CI kırmızı kalır; yargı gerektiren kontroller `kit-agent-linter`'da kalır.
- **Davranış testleri:** `plugins/kg-devkit/evals/`, `plugins/kg-devkit-seo/evals/` ve `plugins/kg-devkit-aso/evals/` altındaki vakalar `claude plugin eval` ile elle koşulur (ücretli model çağrısı).
- **Modeller:** `devops-operator`, `database-reviewer`, `tenant-security-reviewer`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`, `seo-release-reviewer` ve `aso-release-reviewer` `model: opus`, diğerleri `sonnet`.
- **Kit bakım agent'ları:** kaynak `.claude/agents/`, üretilen Codex karşılığı `.codex/agents/` altındadır
  (yalnız bu repoda çalışırken; plugin'e ve `codex/` dağıtımına girmez):
  `kit-doc-sync` (README/doküman kaynakla uyumlu mu; prompt içeriğine bakmaz), `kit-agent-linter` (agent dosyaları: sızıntı, yetki, eşlik, bakım agent'larında tam okuma paragrafı; mekanik
  kontrollerin çoğunu `scripts/lint_plugin.py` yapar, agent çıktısını raporlar) ve `kit-release-notes` (sürüm notu ve `[minor]`/`[major]` önerisi; çıktısı `CHANGELOG.md` girdisi olarak kullanılır). Bu üçü salt-okuma
  çalışır, düzeltmeyi ana oturum yapar. `kit-prompt-sync` agent/skill/kanca/kural değişiminde profil gereksinimi değiştiyse prompt içeriğinin tek sahibidir ve yalnız
  `docs/prompts/generate-project-profile.md` ve `docs/prompts/project-readiness-report.md` dosyalarını günceller (`Edit` aracı vardır, başka dosyaya dokunmaz; `Stop` kancası `plugins/kg-devkit*/` altındaki herhangi bir dosya, kural, profil şablonu veya `agent-requirements.md` değişince ister).
  Codex'te ilk üç agent `sandbox_mode = "read-only"`, `kit-prompt-sync` `workspace-write` taşır; alan ana oturumun
  sandbox'ını geçersiz kılmadığı için iki dosyalık yazma sınırı agent talimatında korunur. Claude `tools` listesi Codex araç erişiminin birebir karşılığı değildir.
  Claude kaynaklarındaki `sonnet`/`opus` model adları korunur; Codex karşılıkları model belirtmez, oturum modelini devralır.
- **Bakım dönüşümü:** `python3 scripts/sync-claude-codex.py` `.claude` kaynaklarını `.codex` karşılıklarına çevirir;
  `--check` fark varsa başarısız olur, `--watch` bir saniyede bir kontrol eder ve Ctrl+C ile durur.
  `.codex/.claude-sync.json` kaynak/çıktı özetleriyle yönetilen dosyaları izler. Özel Codex dosyaları korunur;
  üretilen dosya elle değiştirilmişse üzerine yazmak yerine çakışma bildirir. Desteklenmeyen yeni Claude dosya
  türü veya ayarı sessizce atlanmaz; hata verilir. Bu, bütün Claude özellikleri için genel bir dönüştürücü değildir.
  `scripts/test_sync_claude_codex.py` dönüşüm ve kanca davranışını sınar; CI'da çalışır.
- **Otomatik tetik:** `.claude/settings.json` `Stop` kancası `.claude/hooks/kit-review-gate.py` çalıştırır: agent dosyaları değiştiyse
  `kit-agent-linter`, agent/skill/kural/kanca/betik/workflow/doküman değiştiyse `kit-doc-sync` çalıştırılması istenir. Profil gereksinimi kaynakları (plugin, kural, şablon, `agent-requirements.md`) değiştiyse `kit-prompt-sync` da istenir. Her agent için ayrı, yalnız
  baktığı dosyaların içeriğinden hesaplanan özet tutulur (`.git/kit-review-gate/state.json`): commit atmak veya kanca betiğini düzenlemek
  tetiklemez, ilgili dosyalar değişince o agent bir kez istenir. Kaynak (plugin/kural/betik/workflow) değişip `CHANGELOG.md` son çalıştırmadan
  beri değişmediyse `kit-release-notes` da istenir (özet yoksa, ör. yeni klonda, başlangıç HEAD'deki commit'li içeriktir; dal ve `origin/main` ilerlemesi tetiklemez). Özet başka bir oturumda kaydedildiyse ve o zamandan beri gelen commit'lerin hepsi zaten bir uzak dalda bulunuyorsa (pull/merge), başlangıç yine HEAD'deki içeriktir; aynı oturumda atılan commit'ler, push edilmiş olsalar da, istenir. `plugin.json` dosyalarındaki yalnız `version` değişikliği (sürüm botu) özete girmez. `scripts/test_kit_review_gate.py` bu davranışı sınar; CI'da çalışır. Yalnız bu repoda geçerlidir.
  Codex karşılığı `.codex/hooks.json` içindeki yerel `Stop` kaydıyla `.codex/hooks/kit-review-gate.py` çalıştırır.
  Codex durumu `.git/codex-kit-review-gate/state.json` altında, Claude durumundan ayrı tutulur. Bu kancalar
  inceleme hatırlatıcısıdır; reviewer'ın çalıştığını veya `PASS` verdiğini doğrulamaz.
  Codex'in normal güven arayüzünde proje/kanca güveni etkin olmalıdır; senkronlama betiği güven kaydı yazmaz
  ve onay mekanizmasını atlamaz.
- **Stack paketleri yok:** .NET/React'e özgü kural paketleri bilerek eklenmedi; aynı stack'te ikinci proje gelince çıkarılır.

## Bilinen sınırlar

- Codex tarafı Claude kadar sınanmadı: agent'ların yüklenmesi ve `$verify-change` doğrulandı, diğer skill'ler denenmedi.
- `frontend-browser-tester` gerçek Chrome oturumunda denenmedi.
- Etkileşimli oturumda `bypassPermissions` modunda kancanın `ask` kararının davranışı ve Windows'ta `python` yedeği sınanmadı.
- `verify-change` model tarafından çağrılabilir, ancak denemelerde model iş bitiminde onu kendiliğinden çağırmadı; pratikte
  hâlâ çoğunlukla kullanıcı komutuyla çalışır. Claude'da `hooks/verify_reminder.py` bunu düzenleme sonrası bir kez
  hatırlatarak telafi eder (Bash değişiklikleri ve alt-agent düzenlemeleri hariç); Codex'te yoktur.
- Eval vakalarından kabuk gerektiren ikisi sandbox arka ucu olmayan makinede koşmaz (Linux'ta `bubblewrap` + `socat` gerekir;
  macOS'ta yerleşik sandbox yeterlidir, 2026-12-04'te orada koşulup geçti).
- `release`, `rollback`, `live-check`, `add-migration` canlı bir ortamda uçtan uca çalıştırılmadı; yalnız talimat düzeyinde gözden geçirildi.
- Yerel `.codex/agents/` keşfi ve `Stop` kancası desteği istemciye bağlıdır. Eski veya bu özellikleri
  sunmayan istemcilerde üretilen dosyalar aynı çalışma davranışını garanti etmez; hook güveni ayrıca gereklidir.
