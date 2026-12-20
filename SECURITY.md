# Güvenlik politikası / Security policy

## Güvenlik açığı bildirme / Reporting a vulnerability
Açığı herkese açık issue olarak **açma**. GitHub'da bu reponun **Security → Report a vulnerability** (özel güvenlik
danışmanlığı) bölümünü kullan. Do not open a public issue; use **Security → Report a vulnerability** (private advisory).

## Güven modeli / Trust model
- **Plugin kodu ve talimatları güvenilir sayılır.** `plugins/kg-devkit*/` altındaki `agents`, `skills`, `hooks` ve `rules/` plugin'i kuran
  herkesin Claude Code/Codex oturumunda çalışır. Bu yüzden bu yollardaki her değişiklik `CODEOWNERS` ile sahibinin
  incelemesinden geçer.
- **Agent'lar çalıştıkları reponun `AGENTS.md` dosyasını okur ve uyar.** Güvenmediğin bir repoda kit'i kullanma.
- **`hooks/guard-infra.py` bir ikinci kilittir, güvenlik sınırı değildir.** Canlı ortamı değiştiren veya secret okuyan
  `kubectl`/`oc`/`helm`/`terraform`/`docker`/bulut CLI/migration/dağıtım aracı komutlarını ve `git push --force`,
  `git reset --hard`, `git clean -f` ile secret görünümlü dosyanın stage'lenmesini onaya düşürür (komut metnini
  belirteçlere ayırarak); her komutu yakalamayı garanti etmez. Takma ad, değişken, betik ve MCP çağrıları görünmez.
- **`hooks/agent_run_log.py` yalnız meta veri yazar** (olay, oturum ve agent kimliği/türü, izin modu, zaman, `VERDICT`/`STATUS` değeri); prompt, komut veya
  rapor metni kaydetmez. Dosya yerelde, plugin veri dizininde kalır; `KG_AGENT_LOG=off` ile kapatılır.
- **`hooks/require_outcome.py` yalnız sonuç satırının varlığını zorlar** (`VERDICT:`/`STATUS:`); hükmün doğruluğunu
  kanıtlamaz. Bir reviewer'ın `PASS` demesi incelemenin yeterli olduğu anlamına gelmez.
- **İki kanca da raporu bulmak için agent'ın yerel döküm dosyasının sonunu okuyabilir** (kanca girdisi
  `last_assistant_message` taşısa bile; son 512 KB, yalnız `SubagentHandback` metni). Okunan metinden yalnız `VERDICT`/`STATUS`
  değeri kullanılır; hiçbir yere yazılmaz veya gönderilmez.
- **`hooks/verify_reminder.py` yalnız hatırlatır**; doğrulamanın yapıldığını veya yeterli olduğunu kanıtlamaz. Transkripti
  yerelde okur, yalnız son düzenlemenin araç kimliğini plugin veri dizinine yazar; dosya içeriği veya yol kaydetmez.
- **`second-opinion` repo dışına veri gönderir.** Profilin `Second opinion` alanı `ask` veya `auto` ise soru ve agy'nin
  okuduğu repo dosyaları Antigravity CLI üzerinden Google'a gider; alan yoksa kapalıdır ve kapıyı betik uygular. agy'ye
  verilen `deny` kuralları (shell, yazma, URL, MCP, secret adlı dosyalar, `.git`, repo dışını gösteren linkler) ve değişiklik algısı en iyi çabadır, güvenlik sınırı değildir. agy'nin web araması (`search_web`) kuralla
  kapatılamaz; arama sorguları da Google'a gider. agy her zaman `--remote-control` ile çalışır: konuşmanın tamamı (soru,
  yanıt, agy'nin okuduğu dosya içerikleri ve arama sorguları) hesabın Remote Control görünümünde (Antigravity paneli) de
  görünür. Konuşmayı oradan sürdürmek betiğin dışında çalışır: `deny` kuralları, `--sandbox`, süzülmüş ortam ve
  değişiklik kontrolü yoktur, konuşma da repo dosya içeriklerini taşır (güvenilmeyen bir repoda talimat gibi
  davranabilir). İkinci görüş konuşmasını panelden devam ettirmeyin.
  Repo dosyası veya proje ayarı tek başına açamaz: kullanıcının ev dizinindeki `~/.config/kg-devkit/second-opinion` onay
  dosyası (dosya ve klasörü kullanıcıya ait, başkası yazamaz) repoya izin vermelidir; `*` yerine repo yollarını yazmak daha dardır.
  `KG_SECOND_OPINION=off` her şeyi kapatır. Profil kapısını betik uygular, ama `ask` onayını (`--confirmed`) model verir. Gerçek sınır Claude Code'un Bash izin sorusudur; onu atlayan
  (`auto`/bypass) modlarda betik çağrısını izin kuralıyla `ask`'e düşürmeyi düşün.
- **Yazma yetkisi** yalnız repo sahibi ve belirlenen collaborator'dadır. Dışarıdan katkı fork + PR iledir.

## Katkı vermeden önce / Before contributing
PR'lar `plugins/`, `.claude/`, `.github/`, `scripts/` altını değiştiriyorsa özellikle satır satır incelenir.
Agent talimatlarına gizli komut, dış URL'e veri gönderme veya yetki genişletme eklemeyin.
