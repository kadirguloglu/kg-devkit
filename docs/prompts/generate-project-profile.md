# Prompt: projenin `## Project profile` bölümünü üret (soru-cevap)

kg-devkit agent ve skill'leri çalıştıkları reponun `AGENTS.md` dosyasındaki `## Project profile` bölümünü okur
([şablon](../project-profile-template.md), [gereksinimler](../agent-requirements.md)). Aşağıdaki prompt'u yeni
projenin kök dizininde Claude Code veya Codex'e ver (kg-devkit reposunu açman gerekmez). Önce projeyi araştırır, ardından
ilgili her alanı sana sorar. Bulduğu bilgiyi doğrulatır, bulamadığı bilgiyi senden ister ve cevaplarına göre bölümü yazar.

````markdown
Görev: Bu reponun AGENTS.md dosyasına (yoksa oluştur; CLAUDE.md varsa yalnız oku, yalnız `@AGENTS.md` satırı eksikse bölüm 4'e göre ekletmeyi öner) `## Project profile` bölümünü ekle veya
güncelle. Şablon aşağıda (## 0). Bölüm dışındaki içeriği değiştirme. Önce ilgili soruların yanıtlarını projede ara.
Ardından bulgu olup olmamasına bakmadan ilgili her alanı kullanıcıya sor. Dil: Türkçe. Bu prompt kendi içinde eksiksizdir: kg-devkit reposundaki dosyalara ihtiyaç duymaz.

## 0. Şablon (alan listesi; kullanılmayan alanı silerek doldur)
```markdown
## Project profile

- Layers / dirs: backend=`backend/`, frontend=`frontend/`, mobile=`mobile/` (bağımlılık yönü: ...)
- Commands: start=`...`, status=`...`, lint/typecheck/build=`...`, focused tests=`...`, full tests only when: ...
- Dev app: url=`http://localhost:5173`, test login=`user@example.com` / `<dev şifresi>` (yalnız localhost)
- Mobile (isteğe bağlı): framework (React Native / Flutter / native), hedef platformlar ve en düşük OS sürümleri,
  lint/typecheck/test komutları, native build ve simülatör komutu (yazılmazsa agent çalıştırmaz), native proje konumları
  (mobile-developer okur)
- E2E tests (isteğe bağlı): çatı (ör. Playwright, Cypress), test dizini, komut ve hangi ortama karşı çalıştığı
  (frontend-test-developer okur; yazılmazsa agent uçtan uca test yazmaz ve çatı kurmaz)
- Router / navigation files: `frontend/src/app/router/...`, `.../navigation.ts`
- Rule docs: frontend=`...`, backend=`...`, tests=`...`; technical doc=`docs/...` (hangi bölüm ne için)
- Conventions: soft delete / audit / hata (Result) kuralları, para ve tarih kuralları, kimlik yeniden kullanımı, sunucu-otoriter hesaplamalar, başarısız yazma temizliği
- Tenancy: `none` (tek müşterili; kiracı filtresi, kiracılar arası test ve kapsam sorusu yok) veya `multi` + kiracı anahtarı,
  global filtre ve ayar kapsamı (scope-advisor, tenant-security-reviewer, database-reviewer, backend-test-developer okur;
  yazılmazsa koddan çıkarırlar)
- Scope mechanisms: mevcut büro/müşteri ayarı, özellik bayrağı ve lookup mekanizmalarının adları + belgeleri; kapsam sorusunun metni
  (scope-advisor okur; tenant'sız projede yazma, agent durur)
- Security review: yetki modeli ve güvenlik kural belgesi (tenant-security-reviewer okur); içerik düzeyinde secret
  taraması varsa adı (CI adımı, pre-commit veya `.claude/security-patterns.json`)
- Persistence: ORM=`...`, migration komutu=`...`, migrations dizini=`...`, üretilen migration artefaktları (ör. EF Core: designer/snapshot),
  global filtre bypass API'leri (ör. EF Core `IgnoreQueryFilters`), adlandırma, izin zinciri, API tip üretimi komutu
- API contract: şema/OpenAPI konumu, istemci tipi üretim komutu, versiyonlama ve kullanımdan kaldırma politikası, eski/harici istemciler
  (api-contract-reviewer okur)
- Dependencies: paket yöneticileri ve lockfile konumları, izinli lisanslar, güvenlik taraması komutu, sabitleme/güncelleme politikası, özel registry
  (dependency-supply-chain-reviewer okur)
- Performance: gecikme/boyut bütçeleri, sıcak endpoint ve ekranlar, beklenen veri hacmi, mevcut önbellek mekanizması
  (performance-reviewer okur)
- Observability: log/metrik/trace kütüphaneleri ve kuralları, korelasyon/tenant kimliği, log'a girmeyecek veriler, sağlık endpoint'leri
  (observability-reviewer okur)
- Accessibility (isteğe bağlı): hedef standart ve seviye (ör. WCAG 2.2 AA), desteklenen yardımcı teknolojiler, erişilebilir
  bileşen kütüphanesi, otomatik tarama komutu (accessibility-reviewer okur)
- ASO (isteğe bağlı): uygulama adı ve mağaza bağlantıları, hedef platformlar, ülkeler ve diller, hedef kullanıcı, marka dili,
  doğrulanmış özellikler, analitik olayları, veri dönemi ve mevcut mağaza varlıkları veya kanıt dosyalarının yolları
  (ASO agent'ları okur; kapsam ve kanıt çağrı sırasında da verilebilir)
- SEO (isteğe bağlı): website URL/domain, iş türü ve framework; birincil/hedef ülkeler ve diller; hedef kitle; önemli landing page'ler; rakipler; organik dönüşüm hedefleri; Analytics/Search Console erişilebilirliği; CMS; sitemap konumu; SEO kısıtları; baseline raporlama dönemi
- Finish gate: hangi değişiklik hangi bağımsız kontrolü/reviewer'ı zorunlu kılar (tek kaynak); reviewer geçti ifadesi.
  Web sitesinde robots/meta/canonical/hreflang/sitemap/redirect değişikliği için `kg-devkit-seo:seo-release-reviewer`,
  mağaza metni/görseli için `kg-devkit-aso:aso-release-reviewer` yalnız burada adlandırılırsa zorunlu olur
  (yazılmazsa kit'in varsayılan gate tablosu kullanılır)
- Agents off (isteğe bağlı): bu repoda iş verilmeyecek kit agent'ları ve sebebi, ör. `frontend-developer, frontend-test-developer,
  frontend-browser-tester` (frontend ayrı ekipte); ana oturum ve skill'ler bunları çağırmaz, iş ana oturumda kalır. Gate'in zorunlu
  kıldığı reviewer burada kapatılmaz, önce `Finish gate`'ten çıkarılır (listedeyken tetiklenirse doğrulama engellenir).
  Claude Code'da zorlamak için `.claude/settings.json` → `permissions.deny`: `Agent(kg-devkit:<ad>)`
- Release: changelog dosyası + sürüm kuralı (özellik=minor, düzeltme=patch), commit stili (dil, önek),
  gizli dosya listesi (commit'e girmeyecek)
- Production: cluster context=`...`, namespace=`...`, bulut CLI kimlik komutu, status/deploy/rollback komutları, iş yükü adları,
  sağlık URL'leri ve beklenen kodlar, registry repoları, topoloji sınırları (replika, güncelleme stratejisi, depolama), runbook=`...`, secret konumları,
  postmortem dizini=`docs/postmortems/` (isteğe bağlı; `postmortem` skill'i okur)
- Second opinion (isteğe bağlı): agy=off|ask|auto, timeout=180s, model=<agy model slug>
  (`second-opinion` skill'i okur; yalnız kullanıcının `~/.config/kg-devkit/second-opinion` onay dosyası bu repoya izin veriyorsa geçerlidir; alan yoksa, değer
  geçersizse veya AGENTS.md/CLAUDE.md çelişirse off; timeout `s`/`m`, en çok 15 dk. `auto` sormadan Antigravity CLI'a
  soru gönderir, `ask` her çağrıda onay ister; soru ve agy'nin okuduğu repo dosyaları Google'a gider)
- Report language: Türkçe
- Hard limits: commit/push yetkisi, branch politikası, yasak komutlar (db reset, force-push, ...)
```

## 1. Keşif (yalnız oku; komut çalıştırma, canlı sisteme bağlanma)
Mevcut `## Project profile` varsa önce onu oku ve alanlarını repodaki kaynaklarla karşılaştır. Dolu ve tutarlı alanları da
doğrulatmak için soru listesine al. Çelişen veya eski görünen değerleri işaretle.
Her alan için değeri ve dayanak dosyayı (yol:satır) çıkar:
- Layers / dirs: backend/frontend/mobile/test dizinleri, bağımlılık yönü
- Commands: start, status, lint/typecheck/build, odaklı test, tam test (package.json, Makefile, CI, README)
- Dev app: yerel URL ve test girişi (yalnız repoda belgelenmiş localhost hesabı; şifre/anahtar uydurma). Parola yalnız yerel dev'e özgü, atılabilir ve repoda belgeli hesabınsa ve kullanıcı onaylarsa yazılır; aksi halde parolanın tutulduğu yer yazılır
- Mobile (isteğe bağlı; yalnız mobil uygulama varsa): framework (package.json, pubspec.yaml, Gradle/Xcode projesi), hedef platformlar ve en düşük OS sürümleri, lint/typecheck/test komutları, native build ve simülatör komutu, native proje konumları. Native build/simülatör komutu belgeli değilse yazma; agent çalıştırmaz
- E2E tests (isteğe bağlı; yalnız frontend varsa): uçtan uca test çatısı (Playwright, Cypress vb.), test dizini, komut ve hangi ortama karşı çalıştığı (package.json, CI, config dosyaları). Çatı yoksa alanı yazma; agent çatı kurmaz
- Router / navigation files
- Rule docs ve teknik doküman: docs/ altında frontend, backend, test kural belgeleri ve hangi bölümün ne için olduğu
- Conventions: soft delete, audit, hata/Result stili, para ve tarih, kimlik yeniden kullanımı, sunucu-otoriter hesaplamalar, başarısız yazma temizliği
- Tenancy: tek müşterili mi (`none`), çok kiracılı mı (`multi` + kiracı anahtarı, global filtre, ayar kapsamı); kod, belge ve DB şemasından çıkar. Tek müşterili projede `Tenancy: none` yaz (agent'lar kiracı kontrollerini atlar, tahmin yürütmez)
- Scope mechanisms: müşteri/büro ayarı, özellik bayrağı, lookup mekanizmaları + belgeleri + kapsam sorusunun metni. Tek müşterili projede alanı hiç yazma (`scope-advisor` `NOT-APPLICABLE` döner)
- Security review: yetki modeli ve güvenlik kural belgesi; içerik düzeyinde secret taraması (CI adımı, pre-commit, `.claude/security-patterns.json`) varsa adı
- Persistence: ORM, migration komutu ve dizini, üretilen migration artefaktları (ör. EF Core: designer/snapshot), global filtre bypass API'leri ve ham SQL, adlandırma, izin zinciri, API tip üretimi komutu
- API contract: şema/OpenAPI konumu, istemci tipi üretim komutu, versiyonlama/kullanımdan kaldırma politikası, eski veya harici istemciler
- Dependencies: paket yöneticileri, lockfile konumları, izinli lisanslar, güvenlik taraması komutu, sabitleme/güncelleme politikası, özel registry
- Performance: gecikme/boyut bütçeleri, sıcak endpoint/ekranlar, veri hacmi, önbellek (yalnız belgelenmişse)
- Observability: log/metrik/trace kütüphaneleri ve kuralları, korelasyon/tenant kimliği, log'a girmeyecek veriler, sağlık endpoint'leri
- Accessibility (isteğe bağlı; arayüz varsa): hedef standart ve seviye (WCAG vb.), desteklenen yardımcı teknolojiler, erişilebilir bileşen kütüphanesi, otomatik tarama komutu (CI, package.json, belgeler)
- İsteğe bağlı `ASO` alanı için uygulama adını, mağaza bağlantılarını, platform/ülke/dil kapsamını, hedef kullanıcıyı, marka dilini,
  doğrulanmış özellikleri, analitik olaylarını, veri dönemini ve varlık veya kanıt dosyalarının yollarını ara. Ürün belgelerini,
  mağaza taslaklarını ve mevcut raporları kullan.
- Finish gate: hangi değişiklik hangi bağımsız kontrolü/reviewer'ı gerektirir; reviewer geçti ifadesi (yalnız mevcut belgelerden). Projede web sitesi (SEO) veya mağaza listelemesi (ASO) varsa, ilgili değişikliklerde `seo-release-reviewer` / `aso-release-reviewer` zorunlu olsun mu diye sor; adlandırılmazsa zorunlu olmaz
- Agents off (isteğe bağlı): repodan çıkarılamaz (yalnız mevcut profilde veya `.claude/settings*.json` içindeki `permissions.deny` `Agent(...)` kurallarında iz olabilir); kullanıcıya sor
- Release: changelog + sürüm kuralı, commit stili, commit'e girmeyecek gizli dosyalar (.gitignore ve belgelenmiş dosya listesinden; zaten izlenen/stage edilmiş dosyalar da kapsamdadır)
- Production: orkestratör/hedef (Kubernetes: context+namespace; değilse host/proje/stack), bulut CLI kimlik komutu, status/deploy/rollback komutları,
  sağlık URL'leri ve beklenen kodlar, iş yükü adları, registry repoları, topoloji sınırları ve güncelleme stratejisi, runbook, secret KONUMLARI, postmortem dizini (varsa; yoksa `docs/postmortems/` öner, kullanıcı istemezse yazma).
  Rollback runbook'unda başarılı release kanıtı, image digest → kaynak commit/revision eşlemesi ve uygulanan şemayı salt-okunur doğrulama yöntemi var mı?
  Eski Release deploy/sağlık değerleri Production'da eksikse kullanılabilir; çelişen değerleri kullanıcıya netleştir, yeni yazımda Production'ı kullan.
- SEO (isteğe bağlı): site/domain, iş türü/framework, hedef ülke/diller/kitle, önemli sayfalar, rakipler, organik dönüşüm hedefleri, Analytics/Search Console, CMS, sitemap, kısıtlar ve baseline dönemi; yalnız belgeli değerleri çıkar, eksikleri zorunlu sayma
- Second opinion (isteğe bağlı): repodan çıkarılamaz; mevcut profilde varsa değerini al, yoksa yalnız kullanıcı isterse sor
- Report language ve Hard limits: yasak komutlar, branch politikası, ek kısıtlar

## 2. Eşleştirme: cevaplı / cevapsız
Keşiften sonra ilgili alanları kısa bir tabloda göster (alan | durum | değer/dayanak). Her durum için soru sor.

1. **Bulundu.** Değeri ve `yol:satır` dayanağını paylaş. Güncel ve doğru olduğunu doğrulat veya düzeltmesini iste.
2. **Belirsiz.** Aday değerleri ve dayanaklarını paylaş. Hangisinin geçerli olduğunu sor.
3. **Bulunamadı.** Baktığın dosyaları kısaca belirt ve değeri kullanıcıdan iste.

`Production` hedefi ve deploy komutunu, `Hard limits` ve `Finish gate` alanlarını doğrudan kullanıcıya sor.
`Dev app` kapsamı varsa test girişini de sor (parolayı yalnız yukarıdaki istisna koşullarında ve kullanıcı onayıyla yaz). Kullanıcı `Finish gate` istemezse alanı yazma. Kit'in varsayılan gate tablosu kullanılır.
Kiracı modelini doğrulat ve `Tenancy` alanını her zaman yaz (tek müşterili: `none`, çok kiracılı: `multi` + kiracı anahtarı). Kullanıcı tek müşterili olduğunu doğrularsa `Tenancy: none` yaz ve `Scope mechanisms` ile kiracıya özgü diğer alanları atla.
İsteğe bağlı `Agents off` alanı için tek soruyla bu repoda kullanılmayacak kit agent'ı olup olmadığını sor (ör. frontend ayrı ekipteyse `frontend-developer, frontend-test-developer, frontend-browser-tester`). Tek müşterili proje için `tenant-security-reviewer`'ı kapatmayı önerme, `Tenancy: none` yeter. `Finish gate`'in zorunlu kıldığı bir reviewer (varsayılan tabloda `database-reviewer`, `tenant-security-reviewer`, `api-contract-reviewer`, `dependency-supply-chain-reviewer`) `Agents off`'a yazılamaz: listedeyken doğrulama engellenir; kullanıcı yine de kapatmak isterse önce o reviewer'ı içermeyen bir `Finish gate` yazdırmayı öner. Claude Code'da zorlamak için `.claude/settings.json` (takım) veya `.claude/settings.local.json` içindeki `permissions.deny` kuralını (`Agent(kg-devkit:<ad>)`; ASO/SEO için `kg-devkit-aso:` / `kg-devkit-seo:`) kullanıcıya göster ve yalnız kullanıcı isterse oraya yaz (yalnız bu `permissions.deny` kuralları; başka ayar değişmez); Codex'te yalnız profil satırı geçerlidir. Kullanıcı istemezse alanı yazma.
App Store veya Google Play kapsamı varsa isteğe bağlı `ASO` alanını da aynı şekilde sor.
Frontend varsa ve uçtan uca test çatısı kullanılıyorsa (veya kullanıcı istiyorsa) isteğe bağlı `E2E tests` alanını sor; çatı yoksa yazma.
Mobil uygulama (React Native, Flutter, native iOS/Android) varsa `Layers / dirs` içine mobil dizini ve isteğe bağlı `Mobile` alanını sor; arayüz varsa isteğe bağlı `Accessibility` alanını (hedef standart/seviye) sor. Kullanıcı istemezse veya ilgili iş yoksa alanı yazma.
İsteğe bağlı `Second opinion` alanını yalnız kullanıcı Antigravity CLI (`agy`) ile ikinci görüş istediğini söylerse sor
(mod `ask` veya `auto`, süre, model). Seçenekleri açıkla: `auto` sormadan çalışır; soru ve agy'nin okuduğu repo dosyaları Google'a gider.
Ayrıca agy her zaman `--remote-control` ile çalışır: soru ve yanıt hesabın Antigravity panelinde (Remote Control görünümü) `[kg-devkit second opinion] <sorunun ilk satırı>` başlıklı konuşma olarak da görünür (agy'nin okuduğu dosya içerikleri dahil); konuşmayı panelden sürdürmek skill'in korumalarının (`deny` kuralları, sandbox, değişiklik kontrolü) dışında çalışır, bunu kullanıcıya söyle.
Kullanıcı istemezse alanı yazma (alan yoksa kapalıdır).
Alanı yazmak tek başına yetmez: özellik yalnız kullanıcının repo dışındaki kendi onay dosyası `~/.config/kg-devkit/second-opinion`
bu repoya izin veriyorsa çalışır (home dizini işletim sistemi kullanıcı kaydından çözülür, `$HOME`'dan değil). Dosyada yorum olmayan
her satır `*` (tüm repolar) veya bir reponun mutlak kök yoludur; dosya ve bulunduğu klasör (`~/.config/kg-devkit`) kullanıcıya ait olmalı, grup/herkes tarafından yazılabilir olmamalı; dosya sembolik link olamaz.
Ortam değişkenleri veya proje ayarları bu izni veremez; dosya yoksa her repo kapalıdır, klonlanan bir repo tek başına açamaz.
`KG_SECOND_OPINION=off` her durumda kapatır. Bunu kullanıcıya açıkça söyle; onay dosyasını kendin oluşturma veya değiştirme, yalnız kullanıcıya anlat.
`ASO` ve `SEO` alanlarını yalnız ilgili iş varsa sor ve yaz. ASO agent'ları `kg-devkit-aso`, SEO agent'ları ve `seo-audit`
`kg-devkit-seo` plugin'indedir; ikisi de isteğe bağlıdır, çekirdek `kg-devkit`'ten ayrı kurulur (`claude plugin install
kg-devkit-aso@kg-devkit`, `claude plugin install kg-devkit-seo@kg-devkit`, tercihen `--scope project`). İş varsa plugin'in kurulu
olup olmadığını sor ve eksikse kurulumu öner (kendin kurma); iş yoksa plugin kurmayı önerme ve alanı yazma.

Not: kg-devkit plugin'i kuruluysa aynı işi `/kg-devkit:init-profile` skill'i de yapar; bu prompt plugin olmadan da kullanılabilir.

## 3. Soru-cevap
- Soruları gruplar halinde ve en çok 4 soruyla sor (AskUserQuestion varsa onu kullan: cevaplanabilir seçenekler + "Diğer").
  Her soruda neyi aradığını, nerede baktığını ve varsa önerini söyle. Gizli değerler için yalnız dosya yolunu belirt.
- Kullanıcı "bilmiyorum/geç" derse alanı `BELİRTİLMEMİŞ` yaz; ısrar etme, uydurma.
- İsteğe bağlı `ASO` alanını mevcut ve ilgili bilgilerle doldur. Bilgi yoksa alanı atla. Girdiler çağrı sırasında da verilebilir.
- `Second opinion` alanında `auto` değerini asla kendin seçme veya varsayma; yalnız kullanıcı açıkça `auto` derse yaz (öneri: `ask`).
  Alan yalnız `## Project profile` bölümüne yazılır; HTML yorumu, ``` / `~~~` kod blokları ve 4+ boşlukla girintili satırlar
  yok sayılır (etiket `Second opinion (isteğe bağlı):` da kabul edilir); `AGENTS.md` ile `CLAUDE.md` çelişirse alan kapalı sayılır.
  Teslimde kullanıcının `~/.config/kg-devkit/second-opinion` onay dosyasına bu repoyu (veya `*`) kendisinin eklemesi gerektiğini tekrar hatırlat.
- Kullanıcının bu oturumda yanıtladığı soruyu tekrarlama. Önceki yanıtlar bir alanı kapsam dışı bırakıyorsa o alanı atla.
- Profil taslağında kullanıcının doğruladığı veya düzelttiği değerleri esas al. Bölümü yazmadan önce taslağı özetle ve onay al.

## 4. Yazma kuralları
- Yalnız ilgili alanları yaz, kullanılmayanı sil. Her alan tek satır/kısa madde; uzun açıklama için belgeye link.
- Secret, şifre, token, bağlantı dizesi, özel anahtar ASLA yazma; yalnız dosya yolunu/adını yaz. Tek istisna `Dev app` test girişi
  parolası: yalnız yerel dev ortamına özgü, atılabilir ve repoda zaten belgeli bir hesabınsa ve kullanıcı tam olarak bunu onaylarsa yazılır;
  aksi halde parolanın tutulduğu yeri (dosya veya değişken adı) yaz.
- Production'ı agent'ın açıkça kullanabileceği biçimde yaz (Kubernetes: context+namespace; "geçerli context"e güvenme).
- `Hard limits` yalnız ek kısıt koyar; agent'ların commit/push yapmama kuralını gevşetemez, bunu tekrar yazma.
  `release` skill'i yalnız kullanıcı `/release` çağırınca commit+push yapar; profile "onaysız" ifadesi koyma.
- Plugin kancası `guard-infra` canlıyı değiştiren, secret okuyan, migration/dağıtım aracı çalıştıran ve `git push --force`/`reset --hard`/`clean -f`/secret dosyası `git add` komutlarını, ayrıca bir kit agent'ının içinden gelen `git commit`/`push`/`merge`/`rebase`/`tag`/`cherry-pick`/`revert` komutlarını onaya düşürür (ana oturumun commit'i etkilenmez); profilde bu komutlar "onaysız çalıştırılabilir" yazılmaz.
- Hem `AGENTS.md` hem `CLAUDE.md` varsa ve profil `AGENTS.md` içindeyse, `CLAUDE.md`'de `@AGENTS.md` satırı yoksa kullanıcıdan onay al ve yalnız bu satırı ekle;
  aksi halde ana oturum profili görmez. Profil skill'lerdeki sınırları kaldıramaz, yalnız ekler.

## 5. Doğrulama ve teslim
- Yazdığın her yolun repoda var olduğunu, her komutun package.json/Makefile/CI'da geçtiğini kontrol et (çalıştırma).
- Tek müşterili projede `Tenancy: none` yazıldığını, `Scope mechanisms` ve kiracıya özgü alanların yazılmadığını doğrula.
- `Agents off` yazıldıysa her adın bir kit agent'ı olduğunu ve hiçbirinin `Finish gate`'in zorunlu kıldığı reviewer olmadığını doğrula.
- Raporla: doldurulan alanlar, `BELİRTİLMEMİŞ` kalanlar, kullanıcıdan alınan cevaplar, açık noktalar.
- Commit ve push yapma; yalnız istenirse yap.
````
