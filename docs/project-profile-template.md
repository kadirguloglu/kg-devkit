# Project profile şablonu

Her projenin `AGENTS.md` (veya `CLAUDE.md`) dosyasına `## Project profile` başlığıyla eklenir.
kg-devkit agent ve skill'leri önce bu bölümü okur. Profil yoksa ASO ve SEO rolleri çağıranın kanıtını kullanır. Diğer rollerin
profil olmadan nasıl çalıştığı [agent gereksinimlerinde](agent-requirements.md) açıklanır.
Yalnız ilgili alanları doldur, kullanılmayanı sil.

Claude Code `AGENTS.md` dosyasını yalnız aynı dizinde veya üstünde `CLAUDE.md` yokken kendiliğinden okur. İkisi de
varsa ve profil `AGENTS.md` içindeyse `CLAUDE.md`'ye `@AGENTS.md` satırını ekle; aksi halde ana oturum profili görmez.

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

Deploy komutu ve sağlık kontrollerinin kaynağı `Production`'dır. Eski profillerde `Release` altında kalan deploy/sağlık
değerleri, `Production`'da karşılığı yoksa kullanılır; iki alandaki değerler çelişirse işlem durur ve netleştirilir.
Rollback runbook'u image digest → kaynak commit/revision eşlemesini, başarılı release kanıtını ve uygulanan şemayı
salt-okunur doğrulama yöntemini belirtir; bu kanıtlar yoksa rollback uygulanmaz.
